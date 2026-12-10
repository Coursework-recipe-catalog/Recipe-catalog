from rest_framework import viewsets

from .models import Favorite, Rating, Review
from .serializers import FavoriteSerializer, RatingSerializer, ReviewSerializer


class FavoriteViewSet(viewsets.ModelViewSet):
    serializer_class = FavoriteSerializer

    def get_queryset(self):
        # Каждый видит и меняет только своё избранное
        return Favorite.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class RatingViewSet(viewsets.ModelViewSet):
    serializer_class = RatingSerializer

    def get_queryset(self):
        # Каждый видит и меняет только свои оценки
        return Rating.objects.filter(author=self.request.user)

    def perform_create(self, serializer):
        # Одна оценка на рецепт: старую оценку автора удаляем, новую сохраняем
        recipe = serializer.validated_data['recipe']
        old_ratings = Rating.objects.filter(recipe=recipe, author=self.request.user)
        for old in old_ratings:
            old.delete()
        serializer.save(author=self.request.user)


class ReviewViewSet(viewsets.ModelViewSet):
    serializer_class = ReviewSerializer

    def get_queryset(self):
        # Администратор работает со всеми отзывами, пользователь - со своими
        if self.request.user.is_staff:
            return Review.objects.all()
        return Review.objects.filter(author=self.request.user)

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
