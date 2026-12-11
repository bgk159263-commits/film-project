"""Маршруты приложения «Каталог фильмов».

Каждый адрес имеет имя (``name``), поэтому в шаблонах используется тег
``{% url %}``, а не «жёстко прописанные» ссылки. Полный список страниц с
описанием приведён в README.md.
"""

from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    # Главная страница — каталог фильмов с карточками и средней оценкой.
    path("", views.film_list, name="film_list"),
    # Страница фильма: описание, отзывы, форма оценки.
    path("films/<int:pk>/", views.film_detail, name="film_detail"),
    # Приём оценки фильма (только POST, только для авторизованных).
    path("films/<int:pk>/rate/", views.rate_film, name="rate_film"),
    # Регистрация нового пользователя.
    path("accounts/register/", views.register, name="register"),
    # Личный кабинет: оценки текущего пользователя.
    path("accounts/profile/", views.profile, name="profile"),
]
