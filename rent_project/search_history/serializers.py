from rest_framework import serializers
from .models import SearchHistory

class SearchHistorySerializer(serializers.ModelSerializer): # <--- Имя класса должно быть ТОЧНО таким
    class Meta:
        model = SearchHistory
        fields = ['id', 'user', 'keyword', 'created_at']
        read_only_fields = ('user', 'created_at')