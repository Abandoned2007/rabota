"""Services API URLs."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api.views import ServiceViewSet, ServiceStageViewSet

router = DefaultRouter()
router.register(r'services', ServiceViewSet, basename='service')
router.register(r'service-stages', ServiceStageViewSet, basename='service-stage')

urlpatterns = [
    path('', include(router.urls)),
]
