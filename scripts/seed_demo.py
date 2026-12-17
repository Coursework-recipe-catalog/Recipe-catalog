from recipes.models import Cuisine, Recipe

COUNTRIES = [
    ('Итальянская кухня', 'it', '380', 42.5, 12.5),
    ('Французская кухня', 'fr', '250', 46.6, 2.5),
    ('Испанская кухня', 'es', '724', 40.2, -3.7),
    ('Греческая кухня', 'gr', '300', 39.1, 22.0),
    ('Турецкая кухня', 'tr', '792', 39.0, 35.0),
    ('Грузинская кухня', 'ge', '268', 42.2, 43.5),
    ('Немецкая кухня', 'de', '276', 51.0, 10.4),
    ('Украинская кухня', 'ua', '804', 49.0, 31.5),
    ('Русская кухня', 'ru', '643', 58.0, 50.0),
    ('Японская кухня', 'jp', '392', 36.5, 138.0),
    ('Китайская кухня', 'cn', '156', 35.0, 103.0),
    ('Тайская кухня', 'th', '764', 15.0, 101.0),
    ('Индийская кухня', 'in', '356', 22.0, 78.0),
    ('Мексиканская кухня', 'mx', '484', 23.0, -102.0),
    ('Марокканская кухня', 'ma', '504', 32.0, -6.5),
    ('Американская кухня', 'us', '840', 39.5, -98.5),
]

for name, code, map_id, lat, lng in COUNTRIES:
    Cuisine.objects.get_or_create(
        code=code,
        defaults={
            'name': name,
            'map_id': map_id,
            'lat': lat,
            'lng': lng,
        }
    )

RECIPE_TO_CODE = {
    'Паста карбонара': 'it',
    'Пицца маргарита': 'it',
    'Тирамису': 'it',
    'Луковый суп': 'fr',
    'Рамен': 'jp',
    'Борщ': 'ua',
}

for title, code in RECIPE_TO_CODE.items():
    cuisine = Cuisine.objects.get(code=code)
    for recipe in Recipe.objects.filter(title=title):
        if recipe.cuisine is None:
            recipe.cuisine = cuisine
            recipe.save()

print('Кухонь:', Cuisine.objects.count())