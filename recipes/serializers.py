from rest_framework import serializers

from .models import Favorite, Rating, Review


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
