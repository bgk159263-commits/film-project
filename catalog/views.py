"""Прототипы представлений приложения «Фильм».

Задание 2 требует не готовый функционал, а каркас приложения: у каждой
страницы уже есть маршрут, представление возвращает настоящий шаблон и
осмысленный ответ, а бизнес-логика помечена комментариями ``TODO`` и будет
дописана в следующих заданиях.

Страницы приложения:
    film_list   — GET  /                        каталог фильмов;
    film_detail — GET  /films/<pk>/             карточка фильма;
    rate_film   — POST /films/<pk>/rate/        выставление оценки;
    register    — GET/POST /accounts/register/  регистрация;
    profile     — GET  /accounts/profile/       оценки пользователя.

Страницы входа, выхода и административная панель подключены готовыми
представлениями Django в ``config/urls.py``.
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import RatingForm, RegisterForm
from .models import Film


def film_list(request):
    """Главная страница: каталог фильмов с карточками и средней оценкой.

    Адрес: ``GET /``. Доступ: любой посетитель, в том числе анонимный.
    """
    films = (
        Film.objects.annotate(
            avg_score=Avg("ratings__score"),
            ratings_count=Count("ratings", distinct=True),
        )
        .order_by("-created_at", "title")
    )
    return render(request, "catalog/film_list.html", {"films": films})


def film_detail(request, pk: int):
    """Страница фильма: описание, отзывы и форма оценки.

    Адрес: ``GET /films/<pk>/``. Доступ: любой посетитель; сама форма
    оценки показывается только авторизованным пользователям.
    """
    film = get_object_or_404(
        Film.objects.annotate(
            avg_score=Avg("ratings__score"),
            ratings_count=Count("ratings", distinct=True),
        ),
        pk=pk,
    )
    ratings = film.ratings.select_related("user")

    user_rating = None
    if request.user.is_authenticated:
        user_rating = ratings.filter(user=request.user).first()

    return render(
        request,
        "catalog/film_detail.html",
        {
            "film": film,
            "ratings": ratings,
            "user_rating": user_rating,
            "form": RatingForm(instance=user_rating),
        },
    )


@login_required
@require_POST
def rate_film(request, pk: int):
    """Приём оценки фильма — прототип.

    Адрес: ``POST /films/<pk>/rate/``. Доступ: только авторизованные.
    Форма проверяется по-настоящему, но запись в базу не выполняется:
    сохранение оценки относится к следующему заданию.
    """
    film = get_object_or_404(Film, pk=pk)
    form = RatingForm(request.POST)

    if form.is_valid():
        # TODO (задание 3): сохранить оценку и вернуть пользователя на страницу фильма.
        # Rating.objects.update_or_create(user=request.user, film=film, defaults=form.cleaned_data)
        messages.success(request, "Оценка принята (прототип: сохранение появится позже).")
    else:
        messages.error(request, "Проверьте оценку: нужен балл от 1 до 5.")

    return redirect("catalog:film_detail", pk=film.pk)


def register(request):
    """Страница регистрации нового пользователя — прототип.

    Адрес: ``GET/POST /accounts/register/``. Доступ: анонимные посетители.
    """
    if request.user.is_authenticated:
        return redirect("catalog:film_list")

    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        # TODO (задание 3): form.save(); login(request, user); redirect на главную.
        messages.success(request, "Данные проверены: создание учётной записи появится позже.")
        return redirect("login")

    return render(request, "catalog/register.html", {"form": form})


@login_required
def profile(request):
    """Личный кабинет: фильмы, которые оценил текущий пользователь.

    Адрес: ``GET /accounts/profile/``. Доступ: только авторизованные.
    """
    ratings = request.user.ratings.select_related("film")
    return render(request, "catalog/profile.html", {"ratings": ratings})
