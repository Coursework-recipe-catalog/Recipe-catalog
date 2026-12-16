from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import ensure_csrf_cookie

from .models import Category, Favorite, Ingredient, Rating, Recipe, Review


def recipe_matches(recipe, q):
    # Ищем слово в названии, описании, способе приготовления и ингредиентах.
    # Всё переводим в маленькие буквы, чтобы "борщ" находил "Борщ".
    # (SQLite не умеет так делать для русских букв, поэтому ищем в Python)
    text = recipe.title + ' ' + recipe.description + ' ' + recipe.instructions
    for ingredient in recipe.ingredients.all():
        text = text + ' ' + ingredient.name
    return q.lower() in text.lower()


def recipe_list(request):
    q = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '')
    ingredient_id = request.GET.get('ingredient', '')

    recipes = Recipe.objects.select_related('category').order_by('-id')
    if category_id.isdigit():
        recipes = recipes.filter(category_id=int(category_id))
    if ingredient_id.isdigit():
        recipes = recipes.filter(ingredients__id=int(ingredient_id))

    found = []
    for recipe in recipes:
        if q == '' or recipe_matches(recipe, q):
            found.append(recipe)

    return render(request, 'recipes/recipe_list.html', {
        'recipes': found[:24],
        'total': len(found),
        'categories': Category.objects.all(),
        'all_ingredients': Ingredient.objects.all(),
        'q': q,
        'category_id': category_id,
        'ingredient_id': ingredient_id,
    })


def category_list(request):
    items = []
    for category in Category.objects.all():
        items.append({'category': category, 'count': category.recipes_set.count()})
    return render(request, 'recipes/category_list.html', {'items': items})


@ensure_csrf_cookie
def recipe_detail(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)
    reviews = recipe.reviews_set.order_by('-id')

    favorite_id = ''
    my_rating = 0
    my_rating_id = ''
    can_manage = False
    if request.user.is_authenticated:
        favorites = Favorite.objects.filter(user=request.user, recipe=recipe)
        if len(favorites) > 0:
            favorite_id = favorites[0].id
        my_ratings = Rating.objects.filter(user=request.user, recipe=recipe)
        if len(my_ratings) > 0:
            my_rating = my_ratings[0].score
            my_rating_id = my_ratings[0].id
        if recipe.author == request.user or request.user.is_staff:
            can_manage = True

    # Пять звёзд для выбора оценки: номер и "закрашена ли звезда"
    rating_buttons = []
    for number in [5, 4, 3, 2, 1]:
        rating_buttons.append({'number': number, 'on': number <= my_rating})

    return render(request, 'recipes/recipe_detail.html', {
        'recipe': recipe,
        'reviews': reviews,
        'favorite_id': favorite_id,
        'my_rating': my_rating,
        'my_rating_id': my_rating_id,
        'rating_buttons': rating_buttons,
        'can_manage': can_manage,
    })


def check_recipe_form(request):
    # Проверяем форму рецепта. Возвращаем список ошибок (пустой, если всё хорошо).
    errors = []
    if request.POST.get('title', '').strip() == '':
        errors.append('Введите название рецепта.')
    if request.POST.get('instructions', '').strip() == '':
        errors.append('Опишите способ приготовления.')

    cook_time = request.POST.get('cook_time', '').strip()
    if not cook_time.isdigit() or int(cook_time) < 1:
        errors.append('Время приготовления - целое число минут, не меньше 1.')

    category_id = request.POST.get('category', '')
    if not category_id.isdigit():
        errors.append('Выберите категорию.')
    elif len(Category.objects.filter(id=int(category_id))) == 0:
        errors.append('Такой категории нет.')

    image_url = request.POST.get('image_url', '').strip()
    if image_url != '' and not image_url.startswith('http'):
        errors.append('Ссылка на фото должна начинаться с http.')
    return errors


def save_recipe(recipe, request):
    # Записываем данные формы в рецепт (общая часть для создания и изменения)
    recipe.title = request.POST.get('title', '').strip()
    recipe.description = request.POST.get('description', '').strip()
    recipe.amounts = request.POST.get('amounts', '').strip()
    recipe.instructions = request.POST.get('instructions', '').strip()
    recipe.image_url = request.POST.get('image_url', '').strip()
    recipe.cook_time = int(request.POST.get('cook_time'))
    recipe.category = Category.objects.get(id=int(request.POST.get('category')))
    recipe.save()

    # Ингредиенты: сначала убираем старые, потом добавляем из строки "свёкла, капуста"
    for old in recipe.ingredients.all():
        recipe.ingredients.remove(old)
    for part in request.POST.get('ingredients', '').split(','):
        name = part.strip().lower()
        if name == '':
            continue
        found = Ingredient.objects.filter(name=name)
        if len(found) > 0:
            ingredient = found[0]
        else:
            ingredient = Ingredient.objects.create(name=name)
        recipe.ingredients.add(ingredient)


@login_required
def recipe_create(request):
    errors = []
    data = {'cook_time': '30'}
    if request.method == 'POST':
        data = request.POST
        errors = check_recipe_form(request)
        if len(errors) == 0:
            recipe = Recipe(author=request.user)
            save_recipe(recipe, request)
            return redirect('recipe_detail', recipe_id=recipe.id)
    return render(request, 'recipes/recipe_form.html', {
        'data': data,
        'errors': errors,
        'categories': Category.objects.all(),
        'is_edit': False,
    })


@login_required
def recipe_edit(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)
    # Менять рецепт может только автор или администратор
    if recipe.author != request.user and not request.user.is_staff:
        raise Http404

    errors = []
    if request.method == 'POST':
        data = request.POST
        errors = check_recipe_form(request)
        if len(errors) == 0:
            save_recipe(recipe, request)
            return redirect('recipe_detail', recipe_id=recipe.id)
    else:
        names = []
        for ingredient in recipe.ingredients.all():
            names.append(ingredient.name)
        data = {
            'title': recipe.title,
            'description': recipe.description,
            'amounts': recipe.amounts,
            'instructions': recipe.instructions,
            'image_url': recipe.image_url,
            'cook_time': recipe.cook_time,
            'category': str(recipe.category_id),
            'ingredients': ', '.join(names),
        }
    return render(request, 'recipes/recipe_form.html', {
        'data': data,
        'errors': errors,
        'categories': Category.objects.all(),
        'is_edit': True,
        'recipe': recipe,
    })


@login_required
def recipe_delete(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)
    if recipe.author != request.user and not request.user.is_staff:
        raise Http404
    if request.method == 'POST':
        recipe.delete()
        return redirect('profile')
    return render(request, 'recipes/recipe_delete.html', {'recipe': recipe})


@login_required
def favorite_add(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)
    if request.method == 'POST':
        if len(Favorite.objects.filter(user=request.user, recipe=recipe)) == 0:
            Favorite.objects.create(user=request.user, recipe=recipe)
    return redirect('recipe_detail', recipe_id=recipe.id)


@login_required
def favorite_remove(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)
    if request.method == 'POST':
        for favorite in Favorite.objects.filter(user=request.user, recipe=recipe):
            favorite.delete()
    return redirect('recipe_detail', recipe_id=recipe.id)


@login_required
def profile(request):
    return render(request, 'recipes/profile.html', {
        'my_recipes': request.user.recipes_set.order_by('-id'),
        'favorites': request.user.favorites_set.order_by('-id'),
        'my_ratings': request.user.ratings_set.order_by('-id'),
        'my_reviews': request.user.reviews_set.order_by('-id'),
    })


@login_required
def dashboard(request):
    if not request.user.is_staff:
        raise Http404

    category_names = []
    category_counts = []
    for category in Category.objects.all():
        category_names.append(category.name)
        category_counts.append(category.recipes_set.count())

    rating_names = []
    rating_counts = []
    for number in [1, 2, 3, 4, 5]:
        rating_names.append('Оценка ' + str(number))
        rating_counts.append(Rating.objects.filter(score=number).count())

    return render(request, 'recipes/dashboard.html', {
        'recipes_count': Recipe.objects.count(),
        'users_count': User.objects.count(),
        'reviews_count': Review.objects.count(),
        'favorites_count': Favorite.objects.count(),
        'category_names': category_names,
        'category_counts': category_counts,
        'rating_names': rating_names,
        'rating_counts': rating_counts,
    })

