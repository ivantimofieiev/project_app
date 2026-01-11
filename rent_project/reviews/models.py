from django.db import models
from django.conf import settings  # Используем settings для связи с пользователем
from django.core.validators import MinValueValidator, MaxValueValidator

from listings.models import Listing


class Review(models.Model):
    listing = models.ForeignKey(Listing, related_name="reviews", on_delete=models.CASCADE)
    # ВАЖНО: Связь с кастомным пользователем
    author = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="reviews", on_delete=models.CASCADE)

    # ВАЖНО: Добавлены валидаторы
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]  # Рейтинг от 1 до 5
    )
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Улучшение: Один отзыв от одного автора на объявление
        unique_together = ('listing', 'author')
