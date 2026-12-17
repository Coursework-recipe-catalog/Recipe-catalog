from django.test import TestCase
from django.contrib.auth.models import User
from recipes.models import Category, Favorite, Rating, Recipe, Review


class ApiTest(TestCase):
    def setUp(self):
        self.anna = User.objects.create_user(username="anna", password="12345")
        self.boris = User.objects.create_user(username="boris", password="12345")
        category = Category.objects.create(name="Супы")
        self.recipe = Recipe.objects.create(
            title="Борщ", description="Описание", instructions="Варить",
            author=self.anna, category=category,
        )

    def test_rating_is_saved_with_right_score(self):
        self.client.login(username="anna", password="12345")
        response = self.client.post("/api/ratings/", {"recipe": self.recipe.id, "score": 4})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Rating.objects.get(user=self.anna).score, 4)

    def test_score_more_than_5_is_rejected(self):
        self.client.login(username="anna", password="12345")
        response = self.client.post("/api/ratings/", {"recipe": self.recipe.id, "score": 7})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Rating.objects.count(), 0)

    def test_score_0_is_rejected(self):
        self.client.login(username="anna", password="12345")
        response = self.client.post("/api/ratings/", {"recipe": self.recipe.id, "score": 0})
        self.assertEqual(response.status_code, 400)

    def test_second_rating_replaces_first(self):
        self.client.login(username="anna", password="12345")
        self.client.post("/api/ratings/", {"recipe": self.recipe.id, "score": 2})
        self.client.post("/api/ratings/", {"recipe": self.recipe.id, "score": 5})
        self.assertEqual(Rating.objects.filter(user=self.anna).count(), 1)
        self.assertEqual(Rating.objects.get(user=self.anna).score, 5)

    def test_average_rating_on_recipe_page(self):
        Rating.objects.create(recipe=self.recipe, user=self.anna, score=4)
        Rating.objects.create(recipe=self.recipe, user=self.boris, score=5)
        response = self.client.get("/recipe/" + str(self.recipe.id) + "/")
        self.assertEqual(response.context["recipe"].average_rating, 4.5)
        self.assertEqual(response.context["recipe"].ratings_count, 2)

    def test_user_sees_only_own_favorites(self):
        Favorite.objects.create(user=self.boris, recipe=self.recipe)
        self.client.login(username="anna", password="12345")
        response = self.client.get("/api/favorites/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 0)


class ApiOpenBugsTest(TestCase):
    def setUp(self):
        self.anna = User.objects.create_user(username="anna", password="12345")
        category = Category.objects.create(name="Супы")
        self.recipe = Recipe.objects.create(
            title="Борщ", description="Описание", instructions="Варить",
            author=self.anna, category=category,
        )

    def test_bug13_rating_without_score_is_rejected(self):
        self.client.login(username="anna", password="12345")
        response = self.client.post("/api/ratings/", {"recipe": self.recipe.id, "value": 2})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Rating.objects.count(), 0)

    def test_bug14_user_can_add_review(self):
        self.client.login(username="anna", password="12345")
        response = self.client.post("/api/reviews/", {"recipe": self.recipe.id, "text": "Вкусно!"})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Review.objects.get().user, self.anna)

    def test_bug15_guest_gets_403_not_500(self):
        response = self.client.get("/api/ratings/")
        self.assertEqual(response.status_code, 403)

    def test_bug14_admin_search_in_reviews(self):
        User.objects.create_superuser(username="admin", password="12345")
        self.client.login(username="admin", password="12345")
        response = self.client.get("/admin/recipes/review/?q=anna")
        self.assertEqual(response.status_code, 200)
