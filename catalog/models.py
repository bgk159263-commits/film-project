"""Модели предметной области «Фильм».

Состав моделей повторяет проект из первого задания:
  * ``Film``   — фильм каталога (название, описание, год, жанр, постер);
  * ``Rating`` — оценка фильма пользователем, то есть связь «многие ко
    многим» между ``User`` и ``Film`` с дополнительными атрибутами.

Пользователь берётся из встроенной модели Django ``auth.User``.
"""

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Avg


class Film(models.Model):
    """Фильм каталога."""

    title = models.CharField("название", max_length=200)
    description = models.TextField("описание", blank=True)
    release_year = models.PositiveSmallIntegerField(
        "год выхода",
        validators=[MinValueValidator(1888), MaxValueValidator(2100)],
    )
    genre = models.CharField("жанр", max_length=100)
    poster = models.URLField(
        "постер",
        blank=True,
        help_text="Ссылка на изображение; поле необязательное.",
    )
    created_at = models.DateTimeField("добавлен в каталог", auto_now_add=True)

    class Meta:
        verbose_name = "фильм"
        verbose_name_plural = "фильмы"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["genre"], name="film_genre_idx"),
        ]

    def __str__(self) -> str:
        return f"{self.title} ({self.release_year})"

    def average_score(self):
        """Средняя оценка фильма.

        Значение не хранится в базе отдельным полем, а вычисляется
        агрегатной функцией AVG при каждом обращении.
        """
        return self.ratings.aggregate(value=Avg("score"))["value"]


class Rating(models.Model):
    """Оценка фильма пользователем: балл от 1 до 5 и необязательный отзыв."""

    SCORE_CHOICES = [(value, str(value)) for value in range(1, 6)]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="ratings",
        verbose_name="пользователь",
    )
    film = models.ForeignKey(
        Film,
        on_delete=models.CASCADE,
        related_name="ratings",
        verbose_name="фильм",
    )
    score = models.PositiveSmallIntegerField(
        "оценка",
        choices=SCORE_CHOICES,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    comment = models.TextField("отзыв", blank=True)
    created_at = models.DateTimeField("создана", auto_now_add=True)
    updated_at = models.DateTimeField("изменена", auto_now=True)

    class Meta:
        verbose_name = "оценка"
        verbose_name_plural = "оценки"
        ordering = ["-created_at"]
        # Один пользователь — не более одной оценки на каждый фильм.
        constraints = [
            models.UniqueConstraint(
                fields=["user", "film"],
                name="unique_rating_per_user_and_film",
            ),
            # Диапазон баллов проверяется и на уровне базы данных.
            models.CheckConstraint(
                condition=models.Q(score__gte=1) & models.Q(score__lte=5),
                name="rating_score_between_1_and_5",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.user} → {self.film}: {self.score}"
