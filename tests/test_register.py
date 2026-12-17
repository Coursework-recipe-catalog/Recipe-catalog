from django.test import TestCase
from django.contrib.auth.models import User


class RegisterTest(TestCase):

    def test_register_new_user(self):
        response = self.client.post("/accounts/register/", {
            "username": "olga",
            "password1": "password123",
            "password2": "password123",
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(User.objects.filter(username="olga").count(), 1)

    def test_short_username(self):
        self.client.post("/accounts/register/", {
            "username": "ol",
            "password1": "password123",
            "password2": "password123",
        })
        self.assertEqual(User.objects.count(), 0)

    def test_short_password(self):
        response = self.client.post("/accounts/register/", {
            "username": "olga",
            "password1": "123",
            "password2": "123",
        })
        self.assertContains(response, "не короче 8 символов")
        self.assertEqual(User.objects.count(), 0)

    def test_passwords_do_not_match(self):
        response = self.client.post("/accounts/register/", {
            "username": "olga",
            "password1": "password123",
            "password2": "password456",
        })
        self.assertContains(response, "Пароли не совпадают")
        self.assertEqual(User.objects.count(), 0)

    def test_username_already_taken(self):
        User.objects.create_user(username="olga", password="password123")
        response = self.client.post("/accounts/register/", {
            "username": "olga",
            "password1": "password123",
            "password2": "password123",
        })
        self.assertContains(response, "уже занято")
        self.assertEqual(User.objects.count(), 1)

    def test_new_user_can_login(self):
        self.client.post("/accounts/register/", {
            "username": "olga",
            "password1": "password123",
            "password2": "password123",
        })
        ok = self.client.login(username="olga", password="password123")
        self.assertTrue(ok)
