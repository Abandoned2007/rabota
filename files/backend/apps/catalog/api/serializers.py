"""Catalog API serializers."""
from rest_framework import serializers
from ..models import Brand, Series, Category, Product, ProductImage, ProductDocument, ProductCharacteristic


class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = ['id', 'name', 'slug', 'logo', 'description', 'website', 'country', 'price_coefficient']


class SeriesSerializer(serializers.ModelSerializer):
    brand = BrandSerializer(read_only=True)
    brand_id = serializers.PrimaryKeyRelatedField(
        queryset=Brand.objects.all(), source='brand', write_only=True
    )

    class Meta:
        model = Series
        fields = ['id', 'brand', 'brand_id', 'name', 'slug', 'description']


class CategorySerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()
    product_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = [
            'id', 'name', 'slug', 'parent', 'image', 'description',
            'meta_title', 'meta_description', 'order', 'children', 'product_count'
        ]

    def get_children(self, obj):
        children = obj.get_children().filter(is_active=True)
        return CategorySerializer(children, many=True).data

    def get_product_count(self, obj):
        return obj.products.filter(is_active=True).count()


class CategoryDetailSerializer(serializers.ModelSerializer):
    parent = CategorySerializer(read_only=True)
    children = CategorySerializer(many=True, read_only=True)

    class Meta:
        model = Category
        fields = [
            'id', 'name', 'slug', 'parent', 'image', 'description',
            'meta_title', 'meta_description', 'order', 'children'
        ]


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['id', 'image', 'alt_text', 'order', 'is_main']


class ProductDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductDocument
        fields = ['id', 'document_type', 'title', 'file', 'file_size']


class ProductCharacteristicSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductCharacteristic
        fields = ['id', 'name', 'value', 'unit', 'order']


class ProductListSerializer(serializers.ModelSerializer):
    """Serializer for product list view."""
    brand = BrandSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    discount_percentage = serializers.ReadOnlyField()

    class Meta:
        model = Product
        fields = [
            'id', 'sku', 'name', 'slug', 'product_type', 'category', 'brand',
            'price', 'old_price', 'discount_percentage', 'is_in_stock',
            'stock_quantity', 'images', 'is_featured', 'is_new', 'is_sale'
        ]


class ProductDetailSerializer(serializers.ModelSerializer):
    """Serializer for product detail view."""
    brand = BrandSerializer(read_only=True)
    series = SeriesSerializer(read_only=True)
    category = CategoryDetailSerializer(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    documents = ProductDocumentSerializer(many=True, read_only=True)
    characteristics = ProductCharacteristicSerializer(many=True, read_only=True)
    discount_percentage = serializers.ReadOnlyField()

    class Meta:
        model = Product
        fields = [
            'id', 'sku', 'name', 'slug', 'product_type', 'category', 'brand', 'series',
            'short_description', 'description', 'price', 'old_price', 'purchase_price',
            'specifications', 'weight', 'dimensions', 'rated_current', 'rated_voltage',
            'number_of_poles', 'ip_rating', 'is_in_stock', 'stock_quantity',
            'delivery_time_days', 'is_3d_model_available', 'model_3d_file',
            'meta_title', 'meta_description', 'images', 'documents', 'characteristics',
            'is_featured', 'is_new', 'is_sale', 'discount_percentage'
        ]


class ProductFilterSerializer(serializers.Serializer):
    """Serializer for product filters."""
    category = serializers.IntegerField(required=False)
    brand = serializers.IntegerField(required=False)
    min_price = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    max_price = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    rated_current_min = serializers.IntegerField(required=False)
    rated_current_max = serializers.IntegerField(required=False)
    ip_rating = serializers.CharField(required=False)
    in_stock = serializers.BooleanField(required=False)
    search = serializers.CharField(required=False)
