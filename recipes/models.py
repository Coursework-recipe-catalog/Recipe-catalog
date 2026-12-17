from django.db import models
from django.contrib.auth.models import User

class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class Ingredient(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name
    
class Cuisine(models.Model):
   name = models.CharField('Название кухни', max_length=100)
   code = models.CharField('Код страны (2 буквы)', max_length=2)
   map_id = models.CharField('Номер страны на карте', max_length=3)
   lat = models.FloatField('Широта')
   lng = models.FloatField('Долгота')
 
   def __str__(self):
       return self.name
   
class Recipe(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    instructions = models.TextField()
    image = models.ImageField(upload_to='recipes/', blank=True, null=True)
    cooking_time = models.PositiveIntegerField(default=30)
    difficulty = models.CharField(max_length=20, default='Легко')
    servings = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    cuisine = models.ForeignKey(Cuisine, on_delete=models.SET_NULL, null=True, blank=True, related_name='recipes')
    category = models.ForeignKey(Category, on_delete=models.PROTECT)
    ingredients = models.ManyToManyField(Ingredient, through='RecipeIngredient')

    def __str__(self):
        return self.title

class RecipeIngredient(models.Model):
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE)
    ingredient = models.ForeignKey(Ingredient, on_delete=models.CASCADE)
    quantity = models.CharField(max_length=50)
    unit = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return self.ingredient.name

class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('user', 'recipe')

    def __str__(self):
        return f"{self.user.username} - {self.recipe.title}"

class Rating(models.Model):
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    score = models.PositiveSmallIntegerField(default=5)

    class Meta:
        unique_together = ('recipe', 'user')

    def __str__(self):
        return f"{self.recipe.title} - {self.score}"

class Review(models.Model):
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.recipe.title}"

class Message(models.Model):
   sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
   recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
   recipe = models.ForeignKey(Recipe, on_delete=models.SET_NULL, null=True, blank=True, related_name='messages')
   text = models.TextField('Текст')
   created = models.DateTimeField(auto_now_add=True)
   is_read = models.BooleanField('Прочитано', default=False)
 
   def __str__(self):
       return f'{self.sender} -> {self.recipient}: {self.text[:30]}'