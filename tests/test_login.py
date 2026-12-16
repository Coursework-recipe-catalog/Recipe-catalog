from django.test import TestCase
from django.contrib.auth.models import User


class LoginTest(TestCase):

    def setUp(self):
        User.objects.create_user(username="anna", password="12345")

    def test_login_with_right_password(self):
        ok = self.client.login(username="anna", password="12345")
        self.assertTrue(ok)

    def test_login_with_wrong_password(self):
        ok = self.client.login(username="anna", password="wrong")
        self.assertFalse(ok)
