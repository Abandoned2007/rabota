"""Blog API URLs."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api.views import ArticleViewSet, ArticleCommentViewSet, ArticleTagViewSet

router = DefaultRouter()
router.register(r'articles', ArticleViewSet, basename='article')
router.register(r'comments', ArticleCommentViewSet, basename='comment')
router.register(r'tags', ArticleTagViewSet, basename='tag')

urlpatterns = [
    path('', include(router.urls)),
]
