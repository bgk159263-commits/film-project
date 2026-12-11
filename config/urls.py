"""Корневые маршруты проекта «Фильм».

Маршруты распределены по трём группам:
  * /admin/    — административная панель Django;
  * /accounts/ — готовые представления входа, выхода и смены пароля;
  * /          — страницы каталога фильмов (приложение catalog).

Полный список страниц и их адресов приведён в README.md и в отчёте.
"""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    # Административная панель: управление каталогом фильмов и оценками.
    path("admin/", admin.site.urls),
    # Готовые представления аутентификации: login, logout, смена пароля.
    # Шаблон входа переопределён в templates/registration/login.html.
    path("accounts/", include("django.contrib.auth.urls")),
    # Страницы каталога: главная, фильм, оценка, регистрация, профиль.
    path("", include("catalog.urls")),
]

admin.site.site_header = "Веб-приложение «Фильм» — администрирование"
admin.site.site_title = "Веб-приложение «Фильм»"
admin.site.index_title = "Управление каталогом фильмов"
