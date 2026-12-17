from django.test import TestCase
from django.contrib.auth.models import User
from recipes.models import Category, Recipe


class PagesTest(TestCase):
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

    def test_admin_login_page_opens(self):
        response = self.client.get("/admin/login/")
        self.assertEqual(response.status_code, 200)

    def test_main_page_opens(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Борщ")

    def test_categories_page_opens(self):
        response = self.client.get("/categories/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Супы")

    def test_recipe_page_opens(self):
        response = self.client.get("/recipe/" + str(self.recipe.id) + "/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Борщ")

    def test_missing_recipe_gives_404(self):
        response = self.client.get("/recipe/9999/")
        self.assertEqual(response.status_code, 404)

    def test_login_page_opens(self):
        response = self.client.get("/accounts/login/")
        self.assertEqual(response.status_code, 200)

    def test_register_page_opens(self):
        response = self.client.get("/accounts/register/")
        self.assertEqual(response.status_code, 200)

    def test_guest_is_sent_to_login_from_add_page(self):
        response = self.client.get("/recipe/add/")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_guest_is_sent_to_login_from_profile(self):
        response = self.client.get("/profile/")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_user_can_open_add_page(self):
        self.client.login(username="anna", password="12345")
        response = self.client.get("/recipe/add/")
        self.assertEqual(response.status_code, 200)

    def test_user_can_open_profile(self):
        self.client.login(username="anna", password="12345")
        response = self.client.get("/profile/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Борщ")

    def test_ordinary_user_cannot_open_dashboard(self):
        self.client.login(username="anna", password="12345")
        response = self.client.get("/dashboard/")
        self.assertEqual(response.status_code, 404)

    def test_staff_can_open_dashboard(self):
        User.objects.create_superuser(username="admin", password="12345")
        self.client.login(username="admin", password="12345")
        response = self.client.get("/dashboard/")
        self.assertEqual(response.status_code, 200)
