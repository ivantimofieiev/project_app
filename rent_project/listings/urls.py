from rest_framework.routers import DefaultRouter
from django.urls import path, include
from .views import (
    ListingViewSet, BookingViewSet, ReviewViewSet, SearchHistoryViewSet,
    RegisterView, PopularSearchView, PopularListingsView # <-- Добавили новые Views
)
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

router = DefaultRouter()
router.register(r'listings', ListingViewSet, basename='listing')
router.register(r'bookings', BookingViewSet, basename='booking')
router.register(r'reviews', ReviewViewSet, basename='review')
router.register(r'search-history', SearchHistoryViewSet, basename='searchhistory')

urlpatterns = [
    # Маршруты, сгенерированные роутером
    path("", include(router.urls)), 
    
    # -----------------------------
    # АУТЕНТИФИКАЦИЯ
    # -----------------------------
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

    # -----------------------------
    # СПЕЦИАЛЬНЫЕ МАРШРУТЫ (СОРТИРОВКА, УПРАВЛЕНИЕ)
    # -----------------------------
    
    # Управление доступностью объявления (ТЗ, п. 1)
    # Предполагается, что 'toggle_active' определен как @action в ListingViewSet
    path(
        'listings/<int:pk>/toggle_active/', 
        ListingViewSet.as_view({'post': 'toggle_active'}), 
        name='listing-toggle-active'
    ),

    # Подтверждение/Отклонение бронирования (ТЗ, п. 4)
    path('bookings/<int:pk>/confirm/', BookingViewSet.as_view({'post': 'confirm'}), name='booking-confirm'),
    path('bookings/<int:pk>/reject/', BookingViewSet.as_view({'post': 'reject'}), name='booking-reject'),
    
    # История и Популярность (ТЗ, п. 8, 9)
    path('search/popular/', PopularSearchView.as_view(), name='popular-searches'),
    path('listings/popular/', PopularListingsView.as_view(), name='popular-listings'),
]