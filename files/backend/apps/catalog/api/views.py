"""Catalog API views."""
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q

from ..models import Brand, Series, Category, Product
from .serializers import (
    BrandSerializer, SeriesSerializer, CategorySerializer,
    CategoryDetailSerializer, ProductListSerializer, ProductDetailSerializer,
    ProductFilterSerializer
)


class BrandViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing brands."""
    queryset = Brand.objects.filter(is_active=True)
    serializer_class = BrandSerializer
    lookup_field = 'slug'
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'price_coefficient']


class SeriesViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing product series."""
    queryset = Series.objects.filter(is_active=True)
    serializer_class = SeriesSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['brand']
    search_fields = ['name']


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing categories."""
    queryset = Category.objects.filter(is_active=True, parent=None)
    serializer_class = CategorySerializer
    lookup_field = 'slug'
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['order', 'name']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return CategoryDetailSerializer
        return CategorySerializer

    @action(detail=True, methods=['get'])
    def products(self, request, slug=None):
        """Get all products in this category (including subcategories)."""
        category = self.get_object()
        # Get all descendant categories
        categories = category.get_descendants(include_self=True)
        products = Product.objects.filter(
            category__in=categories,
            is_active=True
        ).select_related('brand', 'category')
        
        page = self.paginate_queryset(products)
        if page is not None:
            serializer = ProductListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = ProductListSerializer(products, many=True)
        return Response(serializer.data)


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing products with filtering and search."""
    queryset = Product.objects.filter(is_active=True)
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'brand', 'product_type', 'is_in_stock', 'ip_rating']
    search_fields = ['name', 'sku', 'description', 'short_description']
    ordering_fields = ['name', 'price', 'created_at', 'rated_current']
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ProductDetailSerializer
        return ProductListSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Apply filters from query params
        params = self.request.query_params
        
        # Price range
        min_price = params.get('min_price')
        max_price = params.get('max_price')
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        if max_price:
            queryset = queryset.filter(price__lte=max_price)
        
        # Rated current range
        current_min = params.get('rated_current_min')
        current_max = params.get('rated_current_max')
        if current_min:
            queryset = queryset.filter(rated_current__gte=current_min)
        if current_max:
            queryset = queryset.filter(rated_current__lte=current_max)
        
        # In stock filter
        in_stock = params.get('in_stock')
        if in_stock is not None:
            queryset = queryset.filter(is_in_stock=in_stock.lower() == 'true')
        
        # Featured/new/sale filters
        if params.get('featured'):
            queryset = queryset.filter(is_featured=True)
        if params.get('new'):
            queryset = queryset.filter(is_new=True)
        if params.get('sale'):
            queryset = queryset.filter(is_sale=True)
        
        return queryset.select_related('brand', 'category', 'series')

    @action(detail=True, methods=['get'])
    def compare(self, request, pk=None):
        """Compare this product with others."""
        product_ids = request.query_params.getlist('ids')
        if not product_ids:
            return Response(
                {'error': 'Укажите ID товаров для сравнения'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        products = Product.objects.filter(
            id__in=product_ids,
            is_active=True
        ).select_related('brand', 'category')
        
        serializer = ProductDetailSerializer(products, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def search(self, request):
        """Full-text search in products."""
        query = request.query_params.get('q', '')
        if not query:
            return Response({'error': 'Укажите поисковый запрос'}, status=status.HTTP_400_BAD_REQUEST)
        
        products = Product.objects.filter(
            Q(name__icontains=query) |
            Q(sku__icontains=query) |
            Q(description__icontains=query) |
            Q(short_description__icontains=query),
            is_active=True
        ).select_related('brand', 'category')
        
        page = self.paginate_queryset(products)
        if page is not None:
            serializer = ProductListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = ProductListSerializer(products, many=True)
        return Response(serializer.data)
