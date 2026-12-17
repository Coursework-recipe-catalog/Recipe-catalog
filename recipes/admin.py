from django.contrib import admin
from .models import (
    Category, Ingredient, Cuisine, Recipe, RecipeIngredient,
    Favorite, Rating, Review, Message
)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Cuisine)
class CuisineAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'code', 'map_id', 'lat', 'lng')
    search_fields = ('name',)


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'category', 'cuisine', 'author', 'created_at')
    list_filter = ('category', 'cuisine', 'author')
    search_fields = ('title', 'instructions', 'ingredients__name')


@admin.register(RecipeIngredient)
class RecipeIngredientAdmin(admin.ModelAdmin):
    list_display = ('id', 'recipe', 'ingredient', 'quantity', 'unit')
    search_fields = ('recipe__title', 'ingredient__name')


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'recipe')
    list_filter = ('user',)
    search_fields = ('recipe__title', 'user__username')


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ('id', 'recipe', 'user', 'score')
    list_filter = ('score', 'user')
    search_fields = ('recipe__title', 'user__username')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('id', 'recipe', 'user', 'created_at')
    list_filter = ('user',)
    search_fields = ('recipe__title', 'text', 'user__username')


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'sender', 'recipient', 'text', 'created', 'is_read')
    list_filter = ('is_read',)
    search_fields = ('text', 'sender__username', 'recipient__username')