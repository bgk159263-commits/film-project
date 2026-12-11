"""Конфигурация приложения «Каталог фильмов»."""

from django.apps import AppConfig


class CatalogConfig(AppConfig):
    """Приложение с моделями «фильм» и «оценка» и страницами каталога."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "catalog"
    verbose_name = "Каталог фильмов"
