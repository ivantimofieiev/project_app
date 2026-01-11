from rest_framework import serializers
from .models import ViewHistory

# <--- Имя класса должно быть ТОЧНО таким: ViewHistorySerializer
class ViewHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ViewHistory
        fields = ['id', 'user', 'listing', 'viewed_at']
        read_only_fields = ('user', 'viewed_at')