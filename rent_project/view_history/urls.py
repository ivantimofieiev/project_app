from rest_framework.routers import DefaultRouter
from .views import ViewHistoryViewSet

router = DefaultRouter()

# Генерирует: /api/history/view/ (GET, POST)
router.register(r'', ViewHistoryViewSet, basename='view_history')

urlpatterns = router.urls