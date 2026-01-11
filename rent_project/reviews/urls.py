from rest_framework.routers import DefaultRouter

from .views import ReviewViewSet

router = DefaultRouter()

# Генерирует: /api/reviews/ (GET, POST), /api/reviews/{pk}/ (GET, PUT, DELETE)
router.register(r'', ReviewViewSet, basename='review')

urlpatterns = router.urls