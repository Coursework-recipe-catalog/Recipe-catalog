from django.test import TestCase
from django.contrib.auth.models import User
from recipes.models import Category, Recipe, RecipeIngredient


class RecipeFormTest(TestCase):
    def setUp(self):
        self.anna = User.objects.create_user(username="anna", password="12345")
        self.boris = User.objects.create_user(username="boris", password="12345")
        self.category = Category.objects.create(name="Выпечка")

    def good_data(self):
        return {
            "title": "Блины",
            "description": "Тонкие блины",
            "instructions": "Смешать и жарить",
            "cook_time": "40",
            "category": str(self.category.id),
            "ingredients": "Молоко, Мука",
            "amounts": "молоко - 500 мл\nмука - 200 г",
        }

    def make_recipe(self):
        return Recipe.objects.create(
            title="Блины", description="Описание", instructions="Жарить",
            author=self.anna, category=self.category,
        )

    def test_user_adds_recipe(self):
        self.client.login(username="anna", password="12345")
        response = self.client.post("/recipe/add/", self.good_data())
        self.assertEqual(response.status_code, 302)
        recipe = Recipe.objects.get(title="Блины")
        self.assertEqual(recipe.author, self.anna)
        self.assertEqual(recipe.cooking_time, 40)

    def test_ingredients_and_amounts_are_saved(self):
        self.client.login(username="anna", password="12345")
        self.client.post("/recipe/add/", self.good_data())
        recipe = Recipe.objects.get(title="Блины")
        self.assertEqual(recipe.ingredients.count(), 2)
        milk = RecipeIngredient.objects.get(recipe=recipe, ingredient__name="молоко")
        self.assertEqual(milk.quantity, "500 мл")

    def test_empty_title_is_not_saved(self):
        self.client.login(username="anna", password="12345")
        data = self.good_data()
        data["title"] = ""
        response = self.client.post("/recipe/add/", data)
        self.assertContains(response, "Введите название рецепта")
        self.assertEqual(Recipe.objects.count(), 0)

    def test_zero_time_is_not_saved(self):
        self.client.login(username="anna", password="12345")
        data = self.good_data()
        data["cook_time"] = "0"
        self.client.post("/recipe/add/", data)
        self.assertEqual(Recipe.objects.count(), 0)

    def test_text_time_is_not_saved(self):
        self.client.login(username="anna", password="12345")
        data = self.good_data()
        data["cook_time"] = "полчаса"
        self.client.post("/recipe/add/", data)
        self.assertEqual(Recipe.objects.count(), 0)

    def test_guest_cannot_add_recipe(self):
        self.client.post("/recipe/add/", self.good_data())
        self.assertEqual(Recipe.objects.count(), 0)

    def test_author_edits_recipe(self):
        recipe = self.make_recipe()
        self.client.login(username="anna", password="12345")
        data = self.good_data()
        data["title"] = "Блины с мёдом"
        self.client.post("/recipe/" + str(recipe.id) + "/edit/", data)
        recipe.refresh_from_db()
        self.assertEqual(recipe.title, "Блины с мёдом")

    def test_other_user_cannot_edit(self):
        recipe = self.make_recipe()
        self.client.login(username="boris", password="12345")
        data = self.good_data()
        data["title"] = "Чужие блины"
        response = self.client.post("/recipe/" + str(recipe.id) + "/edit/", data)
        self.assertEqual(response.status_code, 404)
        recipe.refresh_from_db()
        self.assertEqual(recipe.title, "Блины")

    def test_admin_can_edit_any_recipe(self):
        recipe = self.make_recipe()
        User.objects.create_superuser(username="admin", password="12345")
        self.client.login(username="admin", password="12345")
        response = self.client.get("/recipe/" + str(recipe.id) + "/edit/")
        self.assertEqual(response.status_code, 200)

    def test_author_deletes_recipe(self):
        recipe = self.make_recipe()
        self.client.login(username="anna", password="12345")
        self.client.post("/recipe/" + str(recipe.id) + "/delete/")
        self.assertEqual(Recipe.objects.count(), 0)

    def test_other_user_cannot_delete(self):
        recipe = self.make_recipe()
        self.client.login(username="boris", password="12345")
        response = self.client.post("/recipe/" + str(recipe.id) + "/delete/")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(Recipe.objects.count(), 1)

    def test_get_does_not_delete(self):
        recipe = self.make_recipe()
        self.client.login(username="anna", password="12345")
        self.client.get("/recipe/" + str(recipe.id) + "/delete/")
        self.assertEqual(Recipe.objects.count(), 1)
