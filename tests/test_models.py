from django.test import TestCase
from django.contrib.auth.models import User
from django.db.models import ProtectedError
from recipes.models import Category, Ingredient, Recipe, RecipeIngredient, Favorite, Rating


class RecipeModelTest(TestCase):

    def setUp(self):
        # setUp запускается перед каждым тестом: готовим данные
        self.user = User.objects.create_user(username="anna", password="12345")
        self.category = Category.objects.create(name="Супы")

    def test_create_recipe(self):
        Recipe.objects.create(
            title="Борщ",
            description="Тестовое описание",
            instructions="Тестовый способ приготовления",
            author=self.user,
            category=self.category,
        )
        self.assertEqual(Recipe.objects.count(), 1)

    def test_recipe_title(self):
        recipe = Recipe.objects.create(
            title="Борщ",
            description="Тестовое описание",
            instructions="Тестовый способ приготовления",
            author=self.user,
            category=self.category,
        )
        self.assertEqual(recipe.title, "Борщ")
        self.assertEqual(str(recipe), "Борщ")

    def test_recipe_default_values(self):
        recipe = Recipe.objects.create(
            title="Борщ",
            description="Тестовое описание",
            instructions="Тестовый способ приготовления",
            author=self.user,
            category=self.category,
        )
        self.assertEqual(recipe.cooking_time, 30)
        self.assertEqual(recipe.difficulty, "Легко")
        self.assertEqual(recipe.servings, 1)


class CategoryIngredientTest(TestCase):

    def test_category_name(self):
        category = Category.objects.create(name="Десерты")
        self.assertEqual(str(category), "Десерты")

    def test_category_with_recipes_cannot_be_deleted(self):
        # у поля category в Recipe стоит on_delete=PROTECT
        user = User.objects.create_user(username="anna", password="12345")
        category = Category.objects.create(name="Супы")
        Recipe.objects.create(
            title="Борщ",
            description="Тестовое описание",
            instructions="Тестовый способ приготовления",
            author=user,
            category=category,
        )
        with self.assertRaises(ProtectedError):
            category.delete()

    def test_ingredient_name(self):
        ingredient = Ingredient.objects.create(name="Мука")
        self.assertEqual(str(ingredient), "Мука")


class RecipeIngredientTest(TestCase):

    def test_add_ingredient_to_recipe(self):
        user = User.objects.create_user(username="anna", password="12345")
        category = Category.objects.create(name="Выпечка")
        recipe = Recipe.objects.create(
            title="Блины",
            description="Тестовое описание",
            instructions="Тестовый способ приготовления",
            author=user,
            category=category,
        )
        milk = Ingredient.objects.create(name="Молоко")
        RecipeIngredient.objects.create(
            recipe=recipe, ingredient=milk, quantity="500", unit="мл"
        )
        self.assertEqual(recipe.ingredients.count(), 1)
        self.assertEqual(recipe.ingredients.first().name, "Молоко")


class RatingFavoriteTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="anna", password="12345")
        category = Category.objects.create(name="Супы")
        self.recipe = Recipe.objects.create(
            title="Борщ",
            description="Тестовое описание",
            instructions="Тестовый способ приготовления",
            author=self.user,
            category=category,
        )

    def test_rating_default_score(self):
        rating = Rating.objects.create(recipe=self.recipe, user=self.user)
        self.assertEqual(rating.score, 5)

    def test_add_to_favorites(self):
        Favorite.objects.create(user=self.user, recipe=self.recipe)
        self.assertEqual(Favorite.objects.filter(user=self.user).count(), 1)

