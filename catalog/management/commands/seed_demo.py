"""Наполнение базы демонстрационными фильмами, пользователями и оценками.

Запуск::

    python manage.py seed_demo

Команда идемпотентна: повторный запуск не создаёт дубликаты.
"""

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from catalog.models import Film, Rating

FILMS = [
    {
        "title": "Начало",
        "description": (
            "Дом воров, которые проникают в сны и крадут идеи. Очередной заказ "
            "оказывается обратным: нужно не украсть мысль, а внедрить её."
        ),
        "release_year": 2010,
        "genre": "Фантастика",
    },
    {
        "title": "Матрица",
        "description": (
            "Хакер узнаёт, что привычный мир — компьютерная симуляция, "
            "а человечество используется как источник энергии."
        ),
        "release_year": 1999,
        "genre": "Фантастика",
    },
    {
        "title": "Побег из Шоушенка",
        "description": (
            "Банкир, осуждённый за преступление, которого не совершал, "
            "двадцать лет готовит побег из тюрьмы строгого режима."
        ),
        "release_year": 1994,
        "genre": "Драма",
    },
    {
        "title": "Интерстеллар",
        "description": (
            "Земля гибнет, и группа исследователей отправляется через червоточину "
            "искать новую планету для человечества."
        ),
        "release_year": 2014,
        "genre": "Фантастика",
    },
    {
        "title": "Леон",
        "description": (
            "Одинокий наёмный убийца берёт под защиту девочку из соседней квартиры, "
            "семью которой уничтожили коррумпированные полицейские."
        ),
        "release_year": 1994,
        "genre": "Боевик",
    },
    {
        "title": "Зелёная миля",
        "description": (
            "Надзиратель блока смертников сталкивается с заключённым, "
            "который обладает даром исцеления."
        ),
        "release_year": 1999,
        "genre": "Драма",
    },
    {
        "title": "Паразиты",
        "description": (
            "Бедная семья постепенно устраивается в доме богатых работодателей, "
            "и эта схема приводит к непредсказуемой развязке."
        ),
        "release_year": 2019,
        "genre": "Триллер",
    },
    {
        "title": "Дурак",
        "description": (
            "Сантехник обнаруживает аварийный дом и пытается добиться переселения "
            "жильцов у местных чиновников."
        ),
        "release_year": 2014,
        "genre": "Драма",
    },
]

USERS = [
    ("admin", "Admin12345", {"is_staff": True, "is_superuser": True, "first_name": "Администратор"}),
    ("demo", "Demo12345", {"first_name": "Демо"}),
    ("critic", "Critic12345", {"first_name": "Критик"}),
]

RATINGS = [
    ("demo", "Начало", 5, "Сложный, но очень аккуратный сценарий."),
    ("demo", "Матрица", 5, "Классика, которая не устарела."),
    ("demo", "Побег из Шоушенка", 4, "Сильная драма, немного затянутая."),
    ("demo", "Интерстеллар", 5, "Лучшая визуальная фантастика последних лет."),
    ("critic", "Начало", 4, "Идея сильнее, чем эмоции."),
    ("critic", "Матрица", 5, "Эталон жанра."),
    ("critic", "Паразиты", 5, "Точный социальный гротеск."),
    ("critic", "Дурак", 4, "Жёстко, но честно."),
    ("admin", "Зелёная миля", 4, "Крепкая экранизация Кинга."),
]


class Command(BaseCommand):
    help = "Создаёт демонстрационные фильмы, пользователей и оценки."

    def handle(self, *args, **options):
        films = {}
        for data in FILMS:
            defaults = {key: value for key, value in data.items() if key != "title"}
            film, created = Film.objects.get_or_create(title=data["title"], defaults=defaults)
            films[film.title] = film
            if created:
                self.stdout.write(f"  + фильм «{film.title}»")

        users = {}
        for username, password, extra in USERS:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={"email": f"{username}@example.com", **extra},
            )
            if created:
                user.set_password(password)
                user.save()
                self.stdout.write(f"  + пользователь {username}")
            users[username] = user

        for username, title, score, comment in RATINGS:
            Rating.objects.update_or_create(
                user=users[username],
                film=films[title],
                defaults={"score": score, "comment": comment},
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Готово: фильмов — {Film.objects.count()}, "
                f"пользователей — {User.objects.count()}, "
                f"оценок — {Rating.objects.count()}."
            )
        )
