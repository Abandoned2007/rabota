"""Documents API URLs."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api.views import InvoiceViewSet, SpecificationViewSet, ActViewSet, CommercialProposalViewSet

router = DefaultRouter()
router.register(r'invoices', InvoiceViewSet, basename='invoice')
router.register(r'specifications', SpecificationViewSet, basename='specification')
router.register(r'acts', ActViewSet, basename='act')
router.register(r'proposals', CommercialProposalViewSet, basename='proposal')

urlpatterns = [
    path('', include(router.urls)),
]
