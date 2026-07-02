"""Warehouse API URLs."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api.views import StockItemViewSet, StockReservationViewSet, StockMovementViewSet

router = DefaultRouter()
router.register(r'stock', StockItemViewSet, basename='stock')
router.register(r'reservations', StockReservationViewSet, basename='reservation')
router.register(r'movements', StockMovementViewSet, basename='movement')

urlpatterns = [
    path('', include(router.urls)),
]
