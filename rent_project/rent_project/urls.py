from django.contrib import admin
from django.urls import path, include

# Импорт для Swagger (drf-spectacular)
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView 
from django.views.generic.base import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    
    path('', RedirectView.as_view(url='api/schema/swagger-ui/', permanent=False), name='root-redirect'),
    # 1. API Schema & Docs
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/schema/swagger-ui/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),

    # 2. Основное API (объявления, бронирования, отзывы)
    path('api/', include('listings.urls')), 
    
    # 3. Аутентификация (если используется dj-rest-auth)
    # path('api/auth/', include('dj_rest_auth.urls')),
    # path('api/auth/register/', include('dj_rest_auth.registration.urls')),
]