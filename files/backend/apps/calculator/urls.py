"""Calculator API URLs."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api.views import CalculatorViewSet, CalculationResultViewSet

router = DefaultRouter()
router.register(r'calculator', CalculatorViewSet, basename='calculator')
router.register(r'calculations', CalculationResultViewSet, basename='calculation')

urlpatterns = [
    path('', include(router.urls)),
]
