from django.test import TestCase
from django.contrib.auth.models import User
from recipes.models import Category, Ingredient, Recipe, RecipeIngredient


class SearchTest(TestCase):
    def setUp(self):
        user = User.objects.create_user(username="anna", password="12345")
        self.soups = Category.objects.create(name="Супы")
        self.baking = Category.objects.create(name="Выпечка")
        self.borsch = Recipe.objects.create(
            title="Борщ", description="Красный суп",
            instructions="Варить свёклу", author=user, category=self.soups,
        )
        self.pancakes = Recipe.objects.create(
            title="Блины", description="Тонкие блины",
            instructions="Жарить на сковороде", author=user, category=self.baking,
        )
        self.milk = Ingredient.objects.create(name="молоко")
        RecipeIngredient.objects.create(
            recipe=self.pancakes, ingredient=self.milk, quantity="500 мл"
        )

    def test_search_by_title(self):
        response = self.client.get("/?q=борщ")
        self.assertContains(response, "Борщ")
        self.assertNotContains(response, "Блины")

    def test_search_by_ingredient_name(self):
        response = self.client.get("/?q=молоко")
        self.assertContains(response, "Блины")
        self.assertNotContains(response, "Борщ")

    def test_search_by_cooking_method(self):
        response = self.client.get("/?q=жарить")
        self.assertContains(response, "Блины")
        self.assertNotContains(response, "Борщ")

    def test_filter_by_category(self):
        response = self.client.get("/?category=" + str(self.soups.id))
        self.assertContains(response, "Борщ")
        self.assertNotContains(response, "Блины")

    def test_filter_by_ingredient(self):
        response = self.client.get("/?ingredient=" + str(self.milk.id))
        self.assertContains(response, "Блины")
        self.assertNotContains(response, "Борщ")

    def test_nothing_found(self):
        response = self.client.get("/?q=пицца")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total"], 0)

    def test_wrong_category_does_not_break_page(self):
        response = self.client.get("/?category=abc")
        self.assertEqual(response.status_code, 200)
