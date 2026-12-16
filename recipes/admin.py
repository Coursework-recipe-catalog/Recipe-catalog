from django.contrib import admin
from .models import Category, Ingredient, Recipe, RecipeIngredient, Favorite, Rating, Review

admin.site.register(Category)
admin.site.register(Ingredient)
admin.site.register(Recipe)
admin.site.register(RecipeIngredient)
admin.site.register(Favorite)
admin.site.register(Rating)
admin.site.register(Review)