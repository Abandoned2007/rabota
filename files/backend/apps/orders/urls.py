"""Orders API URLs."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api.views import OrderViewSet, OrderStatusHistoryViewSet

router = DefaultRouter()
router.register(r'orders', OrderViewSet, basename='order')
router.register(r'order-history', OrderStatusHistoryViewSet, basename='order-history')

urlpatterns = [
    path('', include(router.urls)),
]
