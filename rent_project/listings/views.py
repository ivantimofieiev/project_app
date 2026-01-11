# C:\dev\november\12\Booking\rent_project\listings\views.py

from datetime import date
from django.contrib.auth import get_user_model # Импортируем функцию
from django.db import models
from django.db.models import Count
from rest_framework import generics
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.response import Response

from .filters import ListingFilter
from .models import Listing, Booking, Review, SearchHistory, ViewHistory
from .permissions import IsOwnerOrReadOnly
from .serializers import ListingSerializer, BookingSerializer, ReviewSerializer, UserRegisterSerializer, \
    SearchHistorySerializer

# ==========================================================
# 1. ГЛАВНОЕ ИСПРАВЛЕНИЕ: Получаем класс кастомного пользователя
# ==========================================================
User = get_user_model()


# User registration endpoint
class RegisterView(generics.CreateAPIView):
    # Теперь User корректно определен как ваша модель users.User
    queryset = User.objects.all()
    serializer_class = UserRegisterSerializer
    permission_classes = (permissions.AllowAny,)


class ListingViewSet(viewsets.ModelViewSet):
    queryset = Listing.objects.all().select_related('owner')
    serializer_class = ListingSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]
    filter_backends = (SearchFilter, OrderingFilter)
    search_fields = ('title','description')
    # views_count должно быть полем в вашей модели Listing
    ordering_fields = ('price','created_at','views_count') 

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def toggle_active(self, request, pk=None):
        listing = self.get_object()
        if listing.owner != request.user:
            return Response(status=status.HTTP_403_FORBIDDEN)
        listing.active = not listing.active
        # Используем F() для атомарного инкремента, хотя здесь это не нужно
        # listing.save() 
        listing.save(update_fields=['active']) # Оптимизированное сохранение
        return Response({"active": listing.active})

    @action(detail=True, methods=['post'], permission_classes=[permissions.AllowAny])
    def record_view(self, request, pk=None):
        # increments count and saves viewhistory (user may be anonymous)
        listing = self.get_object()
        # Атомарное обновление
        listing.views_count = models.F('views_count') + 1 
        listing.save(update_fields=['views_count'])
        
        # Получаем обновленное значение views_count, если оно нужно в ответе
        listing.refresh_from_db() 
        
        user = request.user if request.user.is_authenticated else None
        ViewHistory.objects.create(user=user, listing=listing)
        return Response({"views_count": listing.views_count})

    @action(detail=False, methods=['get'], permission_classes=[permissions.AllowAny])
    def popular(self, request):
        # ИСПРАВЛЕНИЕ: Сортируем напрямую по views_count (если это поле в модели Listing)
        # Убрали ненужный Count('views_count')
        qs = Listing.objects.order_by('-views_count')[:20] 
        page = self.paginate_queryset(qs)
        serializer = ListingSerializer(page, many=True, context={'request': request})
        return self.get_paginated_response(serializer.data)


class BookingViewSet(viewsets.ModelViewSet):
    queryset = Booking.objects.all().select_related('listing','renter')
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        # renters see own; owners see bookings on their listings
        if self.request.user.is_anonymous:
            return Booking.objects.none()
        # Возвращаем бронирования, где пользователь - арендатор ИЛИ пользователь - владелец объявления
        return Booking.objects.filter(models.Q(renter=user) | models.Q(listing__owner=user)).distinct()

    def perform_create(self, serializer):
        # optional: check date clashes
        serializer.save(renter=self.request.user, status="pending")

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def confirm(self, request, pk=None):
        booking = self.get_object()
        if booking.listing.owner != request.user:
            return Response(status=status.HTTP_403_FORBIDDEN)
        booking.status = "confirmed"
        booking.save(update_fields=['status'])
        return Response(BookingSerializer(booking).data)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def reject(self, request, pk=None):
        booking = self.get_object()
        if booking.listing.owner != request.user:
            return Response(status=status.HTTP_403_FORBIDDEN)
        booking.status = "rejected"
        booking.save(update_fields=['status'])
        return Response(BookingSerializer(booking).data)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def cancel(self, request, pk=None):
        booking = self.get_object()
        # allow renter to cancel if before start_date
        if booking.renter != request.user:
            return Response(status=status.HTTP_403_FORBIDDEN)
        if date.today() > booking.start_date:
            return Response({"detail":"Cannot cancel after start date"}, status=status.HTTP_400_BAD_REQUEST)
        booking.status = "cancelled"
        booking.save(update_fields=['status'])
        return Response(BookingSerializer(booking).data)

class ReviewViewSet(viewsets.ModelViewSet):
    queryset = Review.objects.all().select_related('author','listing')
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

class SearchHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = SearchHistory.objects.all()
    serializer_class = SearchHistorySerializer
    permission_classes = [permissions.IsAuthenticated] # Общие разрешения для просмотра истории

    # ИСПРАВЛЕНИЕ: Разрешаем запись истории для всех (AllowAny), 
    # если хотим записывать анонимные запросы
    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny]) 
    def record(self, request):
        keyword = request.data.get("keyword")
        if keyword:
            # Используем User, который определен в начале файла
            user = request.user if request.user.is_authenticated else None
            SearchHistory.objects.create(user=user, keyword=keyword)
            return Response({"ok":True})
        return Response({"error":"no keyword"}, status=status.HTTP_400_BAD_REQUEST) # Используем status.HTTP_400_BAD_REQUEST

class PopularSearchView(generics.ListAPIView):
    """
    Выводит список самых популярных поисковых запросов.
    """
    # Этот класс должен получить данные из SearchHistory, сгруппировать их по keyword и отсортировать
    # по количеству.
    permission_classes = [permissions.AllowAny]
    
    def get_queryset(self):
        # Используем аннотацию для подсчета частоты каждого ключевого слова
        return SearchHistory.objects.values('keyword')\
            .annotate(count=models.Count('keyword'))\
            .order_by('-count')[:10] # Возвращаем 10 самых популярных
    
    # ВАЖНО: Вам нужно будет создать специальный сериализатор, 
    # который умеет обрабатывать словарь {'keyword': str, 'count': int}

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        # Поскольку мы возвращаем список словарей, а не объектов, 
        # нам не нужен стандартный ListSerializer
        return Response(queryset) 

# 2. PopularListingsView (Для вывода объявлений с наибольшим количеством просмотров)
class PopularListingsView(generics.ListAPIView):
    """
    Выводит список самых популярных объявлений, отсортированных по просмотрам.
    """
    permission_classes = [permissions.AllowAny]
    serializer_class = ListingSerializer
    
    def get_queryset(self):
        # Если views_count - это поле в модели Listing (как предполагается в вашем коде):
        return Listing.objects.order_by('-views_count').select_related('owner')[:20]

# *Примечание: Если вы решили использовать метод @action(detail=False, methods=['get']) def popular 
# в ListingViewSet, как в предыдущем коде, то этот класс PopularListingsView вам не нужен. 
# Выберите один из двух подходов.*