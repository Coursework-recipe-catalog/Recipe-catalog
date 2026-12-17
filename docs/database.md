# База данных: структура, поля и связи

## Назначение

В проекте используется реляционная база данных. В локальной конфигурации Django это SQLite (`db.sqlite3`). Django ORM позволяет описывать таблицы классами Python и выполнять запросы без ручного написания SQL. Источник описанных полей — `recipes/models.py` из основного репозитория (main, e15d999).

## Модели

| Модель | Назначение | Основные поля |
|---|---|---|
| User | Встроенная модель Django | id, username, password (хэш), is_staff, is_superuser и другие стандартные поля |
| Category | Категория блюд | id, name (до 100 символов) |
| Ingredient | Справочник продуктов | id, name (до 100 символов) |
| Recipe | Основная публикация | id, title, description, instructions, image, cooking_time, difficulty, servings, created_at, author, category |
| RecipeIngredient | Состав конкретного рецепта | id, recipe, ingredient, quantity, unit |
| Favorite | Сохранённое блюдо пользователя | id, user, recipe |
| Rating | Оценка блюда пользователем | id, recipe, user, score |
| Review | Текстовый отзыв | id, recipe, user, text, created_at |

В модели Recipe объявлено также поле `ingredients` — связь ManyToManyField с Ingredient через RecipeIngredient. Это не отдельный текстовый столбец.

### Recipe: подробное описание

| Поле | Тип в Django | Назначение |
|---|---|---|
| title | CharField(max_length=200) | Название блюда |
| description | TextField | Краткое описание |
| instructions | TextField | Способ приготовления |
| image | ImageField(upload_to='recipes/', blank=True, null=True) | Необязательное изображение, в БД хранится путь к файлу |
| cooking_time | PositiveIntegerField(default=30) | Время приготовления в минутах |
| difficulty | CharField(max_length=20, default='Легко') | Сложность приготовления |
| servings | PositiveIntegerField(default=1) | Количество порций |
| created_at | DateTimeField(auto_now_add=True) | Дата создания |
| author | ForeignKey(User, CASCADE) | Автор |
| category | ForeignKey(Category, PROTECT) | Категория |
| ingredients | ManyToManyField(Ingredient, through='RecipeIngredient') | Продукты, используемые в рецепте |

### Связующая модель RecipeIngredient

Для каждого ингредиента конкретного рецепта хранится `quantity` (CharField, до 50 символов) и `unit` (CharField, до 20 символов, может быть пустым). Например, для блюда «Омлет» можно создать строки «Яйцо — 2 шт.» и «Молоко — 50 мл». В другом блюде то же молоко будет связано с другим количеством. Благодаря этому не нужно дублировать Ingredient для каждого блюда.

Модель не содержит ограничения уникальности пары recipe/ingredient. Если команда хочет запретить повторное добавление одинакового ингредиента в состав, понадобится дополнительная проверка или ограничение модели.

### Избранное, оценки, отзывы

- Favorite: пара user/recipe уникальна (`unique_together`).
- Rating: пара recipe/user уникальна. `score` — PositiveSmallIntegerField с default=5. Проверка диапазона 1–5 сейчас находится в RatingSerializer. Для целостности при прямой записи из админки или ORM стоит добавить согласованные валидаторы/ограничение модели.
- Review: поле `text`, время создания `created_at`, связи с пользователем и рецептом. Отзывы отделены от оценки, ограничение на одну запись не установлено.

## Связи

```mermaid
erDiagram
    USER ||--o{ RECIPE : authors
    CATEGORY ||--o{ RECIPE : groups
    RECIPE ||--o{ RECIPE_INGREDIENT : contains
    INGREDIENT ||--o{ RECIPE_INGREDIENT : used_in
    USER ||--o{ FAVORITE : saves
    RECIPE ||--o{ FAVORITE : saved_as
    USER ||--o{ RATING : rates
    RECIPE ||--o{ RATING : receives
    USER ||--o{ REVIEW : writes
    RECIPE ||--o{ REVIEW : receives
```

- Один пользователь может создать много рецептов; у рецепта один автор.
- Одна категория может объединять много рецептов; у рецепта одна категория.
- Рецепт и ингредиент связаны как «многие ко многим» через RecipeIngredient.
- Один пользователь сохраняет и оценивает много блюд, одно блюдо сохраняется и оценивается многими пользователями.
- Пользователь может оставить много отзывов; у каждого отзыва один автор и один рецепт.

При удалении пользователя или рецепта связанные объекты с CASCADE удаляются. Удаление ещё используемой категории ограничено PROTECT: сначала рецепты нужно перенести в другую категорию либо удалить осознанно. Удаление ингредиента удаляет его строки состава, а не весь рецепт. Перед удалением данных нужно проверить зависимости.

## Миграции и просмотр данных

В main имеются миграции:

- `recipes/migrations/0001_initial.py` — первоначальная структура.
- `recipes/migrations/0002_rating.py` — рейтинг.
- `recipes/migrations/0003_review.py` — отзыв.

В accounts присутствуют две миграции: первоначальное создание и последующее удаление ранее размещённых там моделей каталога. Актуальные модели каталога находятся в recipes; accounts использует встроенную модель пользователя Django.

После установки зависимостей выполнить:

```bash
python manage.py migrate
python manage.py showmigrations recipes
python manage.py shell
```

Примеры команд ORM в открытой консоли:

```python
from recipes.models import Category, Ingredient, Recipe, RecipeIngredient, Favorite, Rating, Review
Recipe.objects.count()
Category.objects.all()
Recipe.objects.select_related("category", "author").all()[:5]
RecipeIngredient.objects.filter(recipe_id=1)
Rating.objects.filter(recipe_id=1)
exit()
```

В примере id=1 используется только при наличии соответствующего рецепта. Зарегистрированные модели можно просматривать через Django Admin. Для RecipeIngredient в актуальной админке отдельный раздел пока отсутствует; данные доступны через ORM.

Изменения структуры согласуются с Ариной; затем создаётся миграция через `python manage.py makemigrations` и применяется `python manage.py migrate`. Документация и форма актуализируются вслед за изменением моделей.

## Важное для интеграции

Модель хранит `image`, `cooking_time` и состав через RecipeIngredient, тогда как отдельные представления и шаблоны ожидают `image_url`, `cook_time`, `amounts`. Review и Rating имеют поле `user`, а не `author`. Rating хранит `score`, а не `value`. Для согласованной работы системы все эти обращения должны соответствовать модели или документированному преобразованию данных. Это необходимо проверить прежде, чем показывать редактирование рецептов и операции API.
