"""Tenders API URLs."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api.views import TenderViewSet, TenderDocumentViewSet

router = DefaultRouter()
router.register(r'tenders', TenderViewSet, basename='tender')
router.register(r'tender-documents', TenderDocumentViewSet, basename='tender-document')

urlpatterns = [
    path('', include(router.urls)),
]
