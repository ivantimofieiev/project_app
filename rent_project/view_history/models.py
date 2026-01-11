from django.db import models
from django.conf import settings

from listings.models import Listing


class ViewHistory(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="view_history", on_delete=models.CASCADE, null=True, blank=True)
    listing = models.ForeignKey(Listing, related_name="view_history", on_delete=models.CASCADE)
    viewed_at = models.DateTimeField(auto_now_add=True)
