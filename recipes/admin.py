from django.contrib import admin

from .models import Category, Favorite, Ingredient, Rating, Recipe, Review


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'author')  # удалите cook_time
    # filter_horizontal = ('ingredients',)  # удалите эту строку
    list_filter = ('category', 'author')
    search_fields = ('title', 'instructions', 'ingredients__name')
    # filter_horizontal = ('ingredients',)


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'recipe')
    list_filter = ('user',)
    search_fields = ('recipe__title', 'user__username')


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ('recipe', 'user', 'score')  # было author, value
    list_filter = ('score', 'user')              # было value, author
    search_fields = ('recipe__title', 'author__username')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('recipe', 'user', 'created_at')  # было author
    list_filter = ('user',)                           # было author
    search_fields = ('recipe__title', 'text', 'author__username')


Category._meta.verbose_name = 'Category'
Category._meta.verbose_name_plural = 'Category'