from rest_framework import serializers
from .models import Listing, Booking, Review, SearchHistory
from django.contrib.auth import get_user_model

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id","username","email","role")

class ListingSerializer(serializers.ModelSerializer):
    owner = UserSerializer(read_only=True)
    reviews_count = serializers.IntegerField(source="reviews.count", read_only=True)
    class Meta:
        model = Listing
        fields = "__all__"
        read_only_fields = ("owner","views_count","created_at","updated_at")

class BookingSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    class Meta:
        model = Booking
        fields = "__all__"
        read_only_fields = ("user","status","created_at")

class ReviewSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    class Meta:
        model = Review
        fields = "__all__"
        read_only_fields = ("user","created_at")

class SearchHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = SearchHistory
        fields = "__all__"
        read_only_fields = ("user","created_at")


class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ("username", "email", "password")

    def create(self, validated_data):
        # Используем create_user, чтобы пароль захешировался (требование безопасности ТЗ)
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password']
        )
        return user

class ViewHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Listing # Или модель ViewHistory, если она создана отдельно
        fields = "__all__"