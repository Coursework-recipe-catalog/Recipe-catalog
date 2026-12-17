from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views
from .api_views import FavoriteViewSet, RatingViewSet, ReviewViewSet, MessageViewSet

router = DefaultRouter()
router.register('favorites', FavoriteViewSet, basename='favorite')
router.register('ratings', RatingViewSet, basename='rating')
router.register('reviews', ReviewViewSet, basename='review')
router.register('messages', MessageViewSet, basename='message')  # новое

urlpatterns = [
    path('', views.recipe_list, name='recipe_list'),
    path('categories/', views.category_list, name='category_list'),
    path('recipe/add/', views.recipe_create, name='recipe_create'),
    path('recipe/<int:recipe_id>/', views.recipe_detail, name='recipe_detail'),
    path('recipe/<int:recipe_id>/edit/', views.recipe_edit, name='recipe_edit'),
    path('recipe/<int:recipe_id>/delete/', views.recipe_delete, name='recipe_delete'),
    path('recipe/<int:recipe_id>/favorite/add/', views.favorite_add, name='favorite_add'),
    path('recipe/<int:recipe_id>/favorite/remove/', views.favorite_remove, name='favorite_remove'),
    path('profile/', views.profile, name='profile'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('api/', include(router.urls)),
    path('cuisines/', views.cuisine_list, name='cuisine_list'),
    path('recipe/<int:recipe_id>/cook/', views.recipe_cook, name='recipe_cook'),
    path('messages/', views.message_list, name='message_list'),
    path('messages/<int:user_id>/', views.message_dialog, name='message_dialog'),
]