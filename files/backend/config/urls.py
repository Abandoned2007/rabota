"""
URL configuration for ElectroShield project.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from rest_framework import permissions

# Swagger/OpenAPI Schema
schema_view = get_schema_view(
    openapi.Info(
        title="ElectroShield API",
        default_version='v1',
        description="REST API для промышленного B2B/B2G портала электромонтажной компании",
        terms_of_service="https://www.electroshield.ru/terms/",
        contact=openapi.Contact(email="api@electroshield.ru"),
        license=openapi.License(name="Proprietary"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # API Documentation
    path('api/docs/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('api/redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    path('api/swagger.json', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    
    # API v1
    path('api/v1/auth/', include('apps.users.urls')),
    path('api/v1/catalog/', include('apps.catalog.urls')),
    path('api/v1/calculator/', include('apps.calculator.urls')),
    path('api/v1/orders/', include('apps.orders.urls')),
    path('api/v1/warehouse/', include('apps.warehouse.urls')),
    path('api/v1/projects/', include('apps.projects.urls')),
    path('api/v1/blog/', include('apps.blog.urls')),
    path('api/v1/chat/', include('apps.chat.urls')),
    path('api/v1/tenders/', include('apps.tenders.urls')),
    path('api/v1/documents/', include('apps.documents.urls')),
    path('api/v1/services/', include('apps.services.urls')),
    path('api/v1/reviews/', include('apps.reviews.urls')),
    path('api/v1/bonus/', include('apps.bonus.urls')),
    path('api/v1/substitutes/', include('apps.substitutes.urls')),
]

# Serve media and static files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    
    # Debug toolbar
    if 'debug_toolbar' in settings.INSTALLED_APPS:
        import debug_toolbar
        urlpatterns = [
            path('__debug__/', include(debug_toolbar.urls)),
        ] + urlpatterns
