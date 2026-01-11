from rest_framework import serializers
from .models import Review

class ReviewSerializer(serializers.ModelSerializer):
    author_email = serializers.ReadOnlyField(source='author.email')

    class Meta:
        model = Review
        fields = ['id', 'listing', 'author', 'author_email', 'rating', 'comment', 'created_at']
        read_only_fields = ('author', 'created_at')
        # Валидация для уникальности: один отзыв на объявление от пользователя
        validators = [
            serializers.UniqueTogetherValidator(
                queryset=Review.objects.all(),
                fields=['listing', 'author'],
                message="Вы уже оставили отзыв на это объявление."
            )
        ]