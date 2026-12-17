
from django.core.paginator import Paginator
from django.http import Http404
from django.views.decorators.csrf import ensure_csrf_cookie
from .models import Category, Favorite, Ingredient, Rating, Recipe, RecipeIngredient, Review

from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render

from .models import Category, Cuisine, Ingredient, Message, Recipe


def recipe_matches(recipe, q):
    text = recipe.title + ' ' + recipe.description + ' ' + recipe.instructions
    for ingredient in recipe.ingredients.all():
        text = text + ' ' + ingredient.name
    return q.lower() in text.lower()


def add_rating_info(recipe):
    scores = []
    for rating in recipe.rating_set.all():
        scores.append(rating.score)
    recipe.ratings_count = len(scores)
    recipe.reviews_count = recipe.review_set.count()
    recipe.average_rating = 0
    recipe.average_stars = '☆☆☆☆☆'
    if len(scores) > 0:
        average = sum(scores) / len(scores)
        recipe.average_rating = round(average, 1)
        full = round(average)
        recipe.average_stars = '★' * full + '☆' * (5 - full)

def make_amount(item):
    # Количество и единица вместе: "500" и "гр" дают "500 гр"
    return (item.quantity + ' ' + item.unit).strip()


def get_amounts(recipe):
    lines = []
    for item in RecipeIngredient.objects.filter(recipe=recipe):
        amount = make_amount(item)
        if amount == '':
            lines.append(item.ingredient.name)
        else:
            lines.append(item.ingredient.name + ' - ' + amount)
    return '\n'.join(lines)


def recipe_list(request):
    recipes = Recipe.objects.select_related('category').order_by('-id')
    q = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '')
    ingredient_id = request.GET.get('ingredient', '')
    cuisine_id = request.GET.get('cuisine', '')

    if category_id.isdigit():
        recipes = recipes.filter(category_id=int(category_id))
    if ingredient_id.isdigit():
        recipes = recipes.filter(ingredients__id=int(ingredient_id))

    cuisine = None
    if cuisine_id.isdigit():
        recipes = recipes.filter(cuisine_id=int(cuisine_id))
        found_cuisines = Cuisine.objects.filter(id=int(cuisine_id))
        if len(found_cuisines) > 0:
            cuisine = found_cuisines[0]

    found = []
    for recipe in recipes:
        if q == '' or recipe_matches(recipe, q):
            found.append(recipe)
            
    paginator = Paginator(found, 12)
    page = paginator.get_page(request.GET.get('page'))
    for recipe in page:
        add_rating_info(recipe)
    params = request.GET.copy()
    params.pop('page', None)

    context = {
        'recipes': page,
        'page': page,
        'params': params.urlencode(),
        'total': len(found),
        'categories': Category.objects.all(),
        'ingredients': Ingredient.objects.all(),
        'q': q,
        'category_id': category_id,
        'ingredient_id': ingredient_id,
        'cuisine': cuisine,
        'cuisine_id': cuisine_id,
    }
    return render(request, 'recipes/recipe_list.html', context)


def category_list(request):
    items = []
    for category in Category.objects.all():
        items.append({'category': category, 'count': category.recipe_set.count()})
    return render(request, 'recipes/category_list.html', {'items': items})


@ensure_csrf_cookie
def recipe_detail(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)
    add_rating_info(recipe)
    ingredient_rows = []
    for item in RecipeIngredient.objects.filter(recipe=recipe):
        ingredient_rows.append({'ingredient': item.ingredient, 'amount': make_amount(item)})
    reviews = recipe.review_set.order_by('-id')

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

    rating_buttons = []
    for number in [5, 4, 3, 2, 1]:
        rating_buttons.append({'number': number, 'on': number <= my_rating})

    return render(request, 'recipes/recipe_detail.html', {
        'recipe': recipe,
        'ingredient_rows': ingredient_rows,
        'reviews': reviews,
        'favorite_id': favorite_id,
        'my_rating': my_rating,
        'my_rating_id': my_rating_id,
        'rating_buttons': rating_buttons,
        'can_manage': can_manage,
    })


def check_recipe_form(request):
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
    return errors


def save_recipe(recipe, request):
    recipe.title = request.POST.get('title', '').strip()
    recipe.description = request.POST.get('description', '').strip()
    recipe.instructions = request.POST.get('instructions', '').strip()
    recipe.cooking_time = int(request.POST.get('cook_time'))
    recipe.category = Category.objects.get(id=int(request.POST.get('category')))
    if 'image' in request.FILES:
        recipe.image = request.FILES['image']
    recipe.save()

    quantities = {}
    for line in request.POST.get('amounts', '').split('\n'):
        if ' - ' in line:
            name, quantity = line.split(' - ', 1)
            quantities[name.strip().lower()] = quantity.strip()

    RecipeIngredient.objects.filter(recipe=recipe).delete()
    for part in request.POST.get('ingredients', '').split(','):
        name = part.strip().lower()
        if name == '':
            continue
        found = Ingredient.objects.filter(name=name)
        if len(found) > 0:
            ingredient = found[0]
        else:
            ingredient = Ingredient.objects.create(name=name)
        RecipeIngredient.objects.create(recipe=recipe, ingredient=ingredient,
                                        quantity=quantities.get(name, ''))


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
            'amounts': get_amounts(recipe),
            'instructions': recipe.instructions,
            'cook_time': recipe.cooking_time,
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
    my_recipes = list(request.user.recipe_set.order_by('-id'))
    for recipe in my_recipes:
        add_rating_info(recipe)
    favorites = list(request.user.favorite_set.order_by('-id'))
    for favorite in favorites:
        add_rating_info(favorite.recipe)
    return render(request, 'recipes/profile.html', {
        'my_recipes': my_recipes,
        'favorites': favorites,
        'my_ratings': request.user.rating_set.order_by('-id'),
        'my_reviews': request.user.review_set.order_by('-id'),
    })


@login_required
def dashboard(request):
    if not request.user.is_staff:
        raise Http404

    category_names = []
    category_counts = []
    for category in Category.objects.all():
        category_names.append(category.name)
        category_counts.append(category.recipe_set.count())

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


def cuisine_list(request):
    cuisines = []
    for cuisine in Cuisine.objects.order_by('name'):
        recipes = cuisine.recipes.order_by('-id')
        count = recipes.count()
        if count == 0:
            continue  # кухни без рецептов на глобусе не показываем
        top = []
        for recipe in recipes[:2]:
            add_rating_info(recipe)
            top.append({'id': recipe.id, 'title': recipe.title, 'stars': recipe.average_stars})
        cuisines.append({
            'id': cuisine.id,
            'name': cuisine.name,
            'code': cuisine.code,
            'map_id': cuisine.map_id,
            'lat': cuisine.lat,
            'lng': cuisine.lng,
            'count': count,
            'top': top,
        })
    return render(request, 'recipes/cuisine_list.html', {'cuisines': cuisines})


def get_minutes(line):
    words = line.replace(',', ' ').replace('.', ' ').split()
    for i in range(1, len(words)):
        if words[i] in ('мин', 'минут', 'минуты', 'минуту'):
            number = words[i - 1].split('-')[-1]  # для записи «10-15 минут» берём 15
            if number.isdigit():
                return int(number)
    return 0


def recipe_cook(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)
    steps = []
    for line in recipe.instructions.split('\n'):
        line = line.strip()
        if line != '':
            steps.append({'text': line, 'minutes': get_minutes(line)})
    ingredients = []
    for ingredient in recipe.ingredients.all():
        ingredients.append(ingredient.name)
    context = {'recipe': recipe, 'steps': steps, 'ingredients': ingredients}
    return render(request, 'recipes/recipe_cook.html', context)


@login_required
def message_list(request):
    mine = Message.objects.filter(sender=request.user) | Message.objects.filter(recipient=request.user)
    mine = mine.order_by('-id')
    dialogs = []
    seen = []
    for message in mine:
        if message.sender == request.user:
            other = message.recipient
        else:
            other = message.sender
        if other.id in seen:
            continue
        seen.append(other.id)
        unread = Message.objects.filter(sender=other, recipient=request.user, is_read=False).count()
        dialogs.append({
            'user': other,
            'last': message,
            'from_me': message.sender == request.user,
            'unread': unread,
        })
    return render(request, 'recipes/message_list.html', {'dialogs': dialogs})


@login_required
def message_dialog(request, user_id):
    other = get_object_or_404(User, id=user_id)
    if other == request.user:
        return redirect('message_list')

    for message in Message.objects.filter(sender=other, recipient=request.user, is_read=False):
        message.is_read = True
        message.save()

    mine = Message.objects.filter(sender=request.user, recipient=other)
    theirs = Message.objects.filter(sender=other, recipient=request.user)
    messages = (mine | theirs).order_by('id')

    ref_recipe = None
    recipe_id = request.GET.get('recipe', '')
    if recipe_id.isdigit():
        found = Recipe.objects.filter(id=int(recipe_id))
        if len(found) > 0:
            ref_recipe = found[0]

    context = {'other': other, 'messages_list': messages, 'ref_recipe': ref_recipe}
    return render(request, 'recipes/message_dialog.html', context)
