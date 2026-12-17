from django.test import TestCase
from django.contrib.auth.models import User
from recipes.models import Category, Favorite, Recipe


class FavoritesTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="anna", password="12345")
        category = Category.objects.create(name="Супы")
        self.recipe = Recipe.objects.create(
            title="Борщ", description="Описание", instructions="Варить",
            author=self.user, category=category,
        )
        self.add_url = "/recipe/" + str(self.recipe.id) + "/favorite/add/"
        self.remove_url = "/recipe/" + str(self.recipe.id) + "/favorite/remove/"

    def test_add_to_favorites(self):
        self.client.login(username="anna", password="12345")
        self.client.post(self.add_url)
        self.assertEqual(Favorite.objects.filter(user=self.user).count(), 1)

    def test_add_twice_gives_one_record(self):
        self.client.login(username="anna", password="12345")
        self.client.post(self.add_url)
        self.client.post(self.add_url)
        self.assertEqual(Favorite.objects.filter(user=self.user).count(), 1)

    def test_remove_from_favorites(self):
        Favorite.objects.create(user=self.user, recipe=self.recipe)
        self.client.login(username="anna", password="12345")
        self.client.post(self.remove_url)
        self.assertEqual(Favorite.objects.count(), 0)

    def test_guest_cannot_add(self):
        self.client.post(self.add_url)
        self.assertEqual(Favorite.objects.count(), 0)

    def test_favorite_shown_in_profile(self):
        Favorite.objects.create(user=self.user, recipe=self.recipe)
        self.client.login(username="anna", password="12345")
        response = self.client.get("/profile/")
        self.assertEqual(len(response.context["favorites"]), 1)
