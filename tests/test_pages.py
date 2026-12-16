from django.test import TestCase


class PagesTest(TestCase):

    def test_admin_login_page_opens(self):
        response = self.client.get("/admin/login/")
        self.assertEqual(response.status_code, 200)
