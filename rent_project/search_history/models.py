from django.db import models
from django.conf import settings

class SearchHistory(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="search_history", on_delete=models.CASCADE, null=True, blank=True)
    keyword = models.CharField(max_length=200) # Сохранение ключевых слов поиска
    created_at = models.DateTimeField(auto_now_add=True)
