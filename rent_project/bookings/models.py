from django.db import models
from django.conf import settings  # Используем settings для связи с пользователем

from listings.models import Listing

# Используем "listings.Listing", потому что модель Listing находится в другом приложении



class Booking(models.Model):
    STATUS_CHOICES = [
        ("pending", "Ожидает"),
        ("confirmed", "Подтверждено"),
        ("rejected", "Отклонено"),
        ("cancelled", "Отменено"),
    ]
    listing = models.ForeignKey(Listing, related_name="bookings", on_delete=models.CASCADE)
    # ВАЖНО: Связь с кастомным пользователем
    renter = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="bookings", on_delete=models.CASCADE)

    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]