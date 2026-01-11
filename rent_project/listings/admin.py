from django.contrib import admin
from .models import Listing, Booking, Review, SearchHistory, ViewHistory
from django.db.models import Count # Добавляем для возможной оптимизации

@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "owner",
        "city",
        "price",
        "rooms",
        "housing_type",
        "active",
        "get_views_count", # <--- ИСПРАВЛЕНИЕ: Заменили 'views_count' на метод
        "created_at"
    )
    search_fields = ("title", "description", "city", "district", "owner__username")
    list_filter = ("housing_type", "active", "city")
    
    # 1. МЕТОД ДЛЯ ПОДСЧЕТА ПРОСМОТРОВ
    def get_views_count(self, obj):
        # Используем related_name="view_history" из listings.models.ViewHistory
        return obj.view_history.count() 
    
    get_views_count.short_description = "Просмотры" # Устанавливаем заголовок колонки
    
    # 2. ОПТИМИЗАЦИЯ (добавление агрегации для устранения N+1 запроса)
    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        # Агрегируем количество просмотров, чтобы избежать большого количества запросов к БД при загрузке списка
        queryset = queryset.annotate(
            views_count=Count('view_history')
        )
        return queryset
    
    # 3. Разрешаем сортировку по полю "Просмотры" (нужно использовать агрегированное поле)
    get_views_count.admin_order_field = 'views_count'


# Регистрируем остальные модели
# (Используем admin.site.register вместо декоратора, как в вашем коде)
admin.site.register(Booking)
admin.site.register(Review)
admin.site.register(SearchHistory)
admin.site.register(ViewHistory)