# Веб-приложение «Фильм»

Учебный проект по дисциплине «Разработка веб-приложений на Python».
**Задание 2:** создать Django-проект, описать страницы приложения и их адреса,
добавить маршруты и прототипы представлений.

Предметная область — каталог фильмов с пользовательскими оценками (задание 1):
три сущности — пользователь (встроенная модель Django `User`), фильм (`Film`) и
оценка (`Rating`).

## Что реализовано

- проект `config` и приложение `catalog`;
- модели `Film` и `Rating` с ограничениями целостности, миграции, админка;
- восемь страниц и адресов, включая вход, выход и административную панель;
- прототипы представлений: у каждой страницы есть маршрут, шаблон и ответ,
  бизнес-логика отмечена комментариями `TODO`;
- шаблоны, общий `base.html` и стили;
- управляющая команда `seed_demo` с демонстрационными данными;
- 18 автоматических тестов.

## Стек

Python 3.12, Django 5.2.8, SQLite, шаблоны Django, немного CSS без внешних
библиотек.

## Структура проекта

```
film_project/
├── manage.py
├── requirements.txt
├── README.md
├── .gitignore
├── config/                       настройки и корневые маршруты
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── catalog/                      приложение «каталог фильмов»
│   ├── models.py                 Film, Rating
│   ├── views.py                  прототипы представлений
│   ├── urls.py                   маршруты приложения
│   ├── forms.py                  RatingForm, RegisterForm
│   ├── admin.py                  настройка административной панели
│   ├── tests.py                  18 тестов
│   ├── migrations/
│   ├── management/commands/
│   │   └── seed_demo.py          демонстрационные данные
│   └── templates/catalog/        film_list, film_detail, register, profile
├── templates/
│   ├── base.html                 общий каркас страниц
│   └── registration/login.html   страница входа
├── static/css/style.css
└── docs/screens/                 скриншоты страниц
```

## Страницы приложения

| № | Страница | Адрес | Имя маршрута | Доступ | Описание |
|---|----------|-------|--------------|--------|----------|
| 1 | Главная, каталог фильмов | `/` | `catalog:film_list` | все | карточки фильмов: постер, название, год, жанр, средняя оценка |
| 2 | Страница фильма | `/films/<id>/` | `catalog:film_detail` | все | описание, средняя оценка, отзывы, форма оценки |
| 3 | Выставление оценки | `/films/<id>/rate/` | `catalog:rate_film` | авторизованные | приём оценки (только POST), возврат на страницу фильма |
| 4 | Регистрация | `/accounts/register/` | `catalog:register` | анонимные | форма создания учётной записи |
| 5 | Личный кабинет | `/accounts/profile/` | `catalog:profile` | авторизованные | фильмы, которые оценил пользователь |
| 6 | Вход | `/accounts/login/` | `login` | анонимные | форма входа (`django.contrib.auth`) |
| 7 | Выход | `/accounts/logout/` | `logout` | авторизованные | выход из системы (POST) |
| 8 | Административная панель | `/admin/` | `admin:index` | персонал | управление фильмами и оценками |

Дополнительно `django.contrib.auth` даёт страницы смены и восстановления
пароля: `/accounts/password_change/`, `/accounts/password_reset/`.

## Маршруты

`config/urls.py` распределяет адреса по трём группам:

```python
urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("catalog.urls")),
]
```

`catalog/urls.py` содержит маршруты приложения:

```python
app_name = "catalog"

urlpatterns = [
    path("", views.film_list, name="film_list"),
    path("films/<int:pk>/", views.film_detail, name="film_detail"),
    path("films/<int:pk>/rate/", views.rate_film, name="rate_film"),
    path("accounts/register/", views.register, name="register"),
    path("accounts/profile/", views.profile, name="profile"),
]
```

## Запуск

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

В этой рабочей папке Django установлен локально в `..\.pylibs`, поэтому запуск
выполняется так (PowerShell):

```powershell
$env:PYTHONPATH = "E:\zuoye\dojing\.pylibs"
python manage.py runserver
```

Приложение будет доступно по адресу <http://127.0.0.1:8000/>.

## Демонстрационные данные

`python manage.py seed_demo` создаёт 8 фильмов, 9 оценок и трёх пользователей:

| Логин | Пароль | Роль |
|-------|--------|------|
| `admin` | `Admin12345` | суперпользователь, доступ в `/admin/` |
| `demo` | `Demo12345` | обычный пользователь с оценками |
| `critic` | `Critic12345` | обычный пользователь с оценками |

## Тесты

```bash
python manage.py test catalog -v 2
```

18 тестов: маршруты и имена, доступность страниц, редиректы для анонимных
пользователей, только POST для оценки, страница 404, расчёт средней оценки,
уникальность оценки «пользователь — фильм».

Результат последнего запуска: `Ran 18 tests ... OK`.

## Git

Репозиторий уже инициализирован, первый коммит создан в ветке `main`.
Чтобы выложить проект на GitHub:

```bash
git remote add origin https://github.com/<username>/film-project.git
git push -u origin main
```

Если git сообщит о повреждённом индексе (коммит создавался без установленного
git), достаточно пересобрать индекс:

```bash
git reset
```
