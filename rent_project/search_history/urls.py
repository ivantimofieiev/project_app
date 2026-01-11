from rest_framework.routers import DefaultRouter
from .views import SearchHistoryViewSet

router = DefaultRouter()

# Генерирует: /api/history/search/ (GET, POST)
router.register(r'', SearchHistoryViewSet, basename='search_history')

urlpatterns = router.urls