from django.contrib import admin
from .models import Listing, Booking, Review, SearchHistory, ViewHistory

@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ("title","owner","city","price","rooms","housing_type","active","views_count","created_at")
    search_fields = ("title","description","city","district","owner__username")
    list_filter = ("housing_type","active","city")

admin.site.register(Booking)
admin.site.register(Review)
admin.site.register(SearchHistory)
admin.site.register(ViewHistory)

