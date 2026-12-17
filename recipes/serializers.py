from rest_framework import serializers

from .models import Favorite, Rating, Review
from .models import Message


class FavoriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Favorite
        fields = ['id', 'recipe']

    def validate_recipe(self, recipe):
        user = self.context['request'].user
        if len(Favorite.objects.filter(user=user, recipe=recipe)) > 0:
            raise serializers.ValidationError('Рецепт уже в любимых.')
        return recipe


class RatingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rating
        fields = ['id', 'recipe', 'score']
        extra_kwargs = {'score': {'required': True}}

    def validate_score(self, score):
        if score < 1 or score > 5:
            raise serializers.ValidationError('Оценка должна быть от 1 до 5.')
        return score


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ['id', 'recipe', 'text']


class MessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source='sender.username', read_only=True)
    recipe_title = serializers.CharField(source='recipe.title', read_only=True)
    created = serializers.DateTimeField(format='%H:%M', read_only=True)

    class Meta:
        model = Message
        fields = ['id', 'sender', 'sender_name', 'recipient', 'recipe', 'recipe_title', 'text', 'created']
        read_only_fields = ['sender']

    def validate_recipient(self, value):
        if value == self.context['request'].user:
            raise serializers.ValidationError('Нельзя писать самому себе.')
        return value

    def validate_text(self, value):
        if len(value) > 1000:
            raise serializers.ValidationError('Сообщение не длиннее 1000 символов.')
        return value
