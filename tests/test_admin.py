from django.test import TestCase
from django.contrib.auth.models import User


class AdminAccessTest(TestCase):

    def test_anonymous_user_is_redirected(self):
        response = self.client.get("/admin/")
        self.assertEqual(response.status_code, 302)

    def test_ordinary_user_cannot_open_admin(self):
        User.objects.create_user(username="student1", password="12345")
        self.client.login(username="student1", password="12345")
        response = self.client.get("/admin/")
        self.assertEqual(response.status_code, 302)

    def test_superuser_can_open_admin(self):
        User.objects.create_superuser(username="admin", password="12345")
        self.client.login(username="admin", password="12345")
        response = self.client.get("/admin/")
        self.assertEqual(response.status_code, 200)

    def test_superuser_can_open_recipes_list(self):
        User.objects.create_superuser(username="admin", password="12345")
        self.client.login(username="admin", password="12345")
        response = self.client.get("/admin/recipes/recipe/")
        self.assertEqual(response.status_code, 200)
