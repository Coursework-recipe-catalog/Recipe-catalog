# Соответствие проекта практическим занятиям

| ПЗ | Изученные темы | Применение в проекте и подтверждение |
|---|---|---|
| ПЗ 1 | Виртуальная среда, маршруты, шаблоны, базовый шаблон | manage.py, config/urls.py, recipes/urls.py, templates/base.html; настройка venv описана в README. |
| ПЗ 3 | Django-проект и приложения, INSTALLED_APPS, миграции, суперпользователь, admin, вход, выход, login_required | config/settings.py, accounts/, recipes/views.py, recipes/admin.py, recipes/migrations/, шаблон login.html. |
| ПЗ 4 | Модели, ForeignKey, ManyToMany, миграции, ORM, фильтры и ModelAdmin | Category, Ingredient, Recipe, RecipeIngredient, Favorite, Rating, Review; поиск и фильтрация в recipes/views.py, select_related, request.GET; поиск по русским словам через lower() в Python. |
| ПЗ 5 | Tabler через npm, static, CSS, адаптивность, меню | static/vendor/tabler, static/css/style.css, static/js/theme.js, templates/base.html, настройки static. Три темы и хранение выбора в localStorage — дополнительная функция. |
| ПЗ 6 | ApexCharts, дашборд, данные ORM, переиспользуемые компоненты include | dashboard в recipes/views.py, templates/recipes/dashboard.html, templates/components/stat_card.html, bar_chart.html, donut_chart.html, recipe_card.html, stars.html. Требуется проверка запуска. |
| ПЗ 7 | Django REST Framework, сериализаторы, ViewSet, DefaultRouter, валидация, fetch и CSRF | recipes/serializers.py, api_views.py, urls.py, static/js/app.js. Реализованы отдельные маршруты избранного, оценок, отзывов. Необходимо согласовать поля и явные права API. |
| ПЗ 8 | Переменные окружения, процессы развёртывания, Gunicorn, WhiteNoise, PostgreSQL, requirements.txt, collectstatic, check --deploy, healthz, Render | В main подтверждены requirements.txt (включая Gunicorn, WhiteNoise, psycopg и dj-database-url) и локальные settings.py; полноценная бо́евая конфигурация, build.sh, .env.example, /healthz/ и развёрнутая версия не обнаружены. Это задачи DevOps и дальнейшей проверки. |

## Дополнительно к практикам

- ImageField и библиотека Pillow: модель поддерживает хранение изображения; загрузку через пользовательскую форму необходимо согласовать.
- RecipeIngredient: отдельная модель для количества и единицы измерения ингредиента.
- Автотесты Django TestCase в main (объединены из testing/checks): `test_admin.py` (4), `test_login.py` (2), `test_models.py` (9), `test_pages.py` (1). Всего 16 тестовых методов. Результат их выполнения не предоставлен.
- Выбор темы с сохранением в localStorage.

## Проверка соответствия

Таблица составлена по объединённой версии main (e15d999); наличие файлов или кода не доказывает успешное выполнение. Для приёмки необходимо запустить приложение, тесты и сравнить результат с ТЗ. Возможные новые направления описаны в [extend.md](extend.md).
