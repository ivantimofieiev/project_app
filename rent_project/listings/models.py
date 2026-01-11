from django.db import models
from django.conf import settings  # Используем settings для ссылки на кастомного пользователя
from django.core.validators import MinValueValidator, MaxValueValidator

# --- Выбор типа жилья ---
HOUSING_TYPES = [
    ("apartment", "Квартира"),
    ("house", "Дом"),
    ("studio", "Студия"),
    ("room", "Комната"),
]


# --- 1. Модель Объявления (Listing) ---
class Listing(models.Model):
    # ВАЖНО: Связь с кастомным пользователем
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="listings", on_delete=models.CASCADE)

    title = models.CharField(max_length=200)
    description = models.TextField()
    city = models.CharField(max_length=120)
    district = models.CharField(max_length=120, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    rooms = models.PositiveSmallIntegerField()
    housing_type = models.CharField(max_length=20, choices=HOUSING_TYPES)
    active = models.BooleanField(default=True)  # Управление доступностью
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Объявление"
        verbose_name_plural = "Объявления"

    def __str__(self):
        return f"{self.title} — {self.city} ({self.price})"


# --- 2. Модель Бронирования (Booking) ---
class Booking(models.Model):
    # Связь с объявлением и пользователем
    listing = models.ForeignKey(Listing, related_name="bookings", on_delete=models.CASCADE)
    guest = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="bookings", on_delete=models.CASCADE)

    start_date = models.DateField()
    end_date = models.DateField()
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    is_confirmed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Убедимся, что один гость не может забронировать одно и то же объявление дважды на одни и те же даты (проверка пересечения дат должна быть на уровне валидации/бизнес-логики)
        ordering = ["start_date"]
        verbose_name = "Бронирование"
        verbose_name_plural = "Бронирования"

    def __str__(self):
        return f"Бронь {self.listing.title} от {self.guest.username}"


# --- 3. Модель Отзыва (Review) ---
class Review(models.Model):
    listing = models.ForeignKey(Listing, related_name="reviews", on_delete=models.CASCADE)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="reviews", on_delete=models.CASCADE)

    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]  # Рейтинг от 1 до 5
    )
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Один отзыв от одного автора на объявление
        unique_together = ('listing', 'author')
        ordering = ["-created_at"]
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"

    def __str__(self):
        return f"Отзыв на {self.listing.title} ({self.rating}/5)"


# --- 4. Модель Истории Поиска (SearchHistory) ---
class SearchHistory(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="search_history", on_delete=models.CASCADE, null=True, blank=True)
    # Если user не залогинен, поле user будет None.
    
    query_text = models.CharField(max_length=255)
    city = models.CharField(max_length=120, blank=True, null=True)
    min_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    max_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    searched_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-searched_at"]
        verbose_name = "История поиска"
        verbose_name_plural = "Истории поиска"

    def __str__(self):
        return f"Поиск: {self.query_text} в {self.city or 'везде'}"


# --- 5. Модель Истории Просмотров (ViewHistory) ---
class ViewHistory(models.Model):
    listing = models.ForeignKey(Listing, related_name="view_history", on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="view_history", on_delete=models.CASCADE, null=True, blank=True)
    # null=True, blank=True позволяет записывать просмотры незарегистрированных пользователей
    
    viewed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-viewed_at"]
        verbose_name = "Просмотр объявления"
        verbose_name_plural = "История просмотров"

    def __str__(self):
        return f"Просмотр {self.listing.title} пользователем {self.user or 'Гость'}"