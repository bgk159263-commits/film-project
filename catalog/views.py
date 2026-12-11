"""Представления приложения «Фильм».

Каркас страниц создан во втором задании, здесь дописана бизнес-логика:
сохранение оценки и регистрация пользователя с автоматическим входом.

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
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import RatingForm, RegisterForm
from .models import Film, Rating


def film_list(request):
    """Главная страница: каталог фильмов с поиском, фильтром и сортировкой.

    Адрес: ``GET /``. Доступ: любой посетитель, в том числе анонимный.

    Параметры запроса:
        ``q``      — подстрока для поиска по названию и описанию;
        ``genre``  — точное название жанра;
        ``sort``   — порядок: ``new`` (по умолчанию), ``rating``, ``year``.
    """
    films = Film.objects.annotate(
        avg_score=Avg("ratings__score"),
        ratings_count=Count("ratings", distinct=True),
    )

    query = request.GET.get("q", "").strip()
    genre = request.GET.get("genre", "").strip()
    sort = request.GET.get("sort", "new")

    if query:
        films = films.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if genre:
        films = films.filter(genre=genre)

    ordering = {
        "new": ["-created_at", "title"],
        "rating": ["-avg_score", "title"],
        "year": ["-release_year", "title"],
    }.get(sort, ["-created_at", "title"])
    films = films.order_by(*ordering)

    return render(
        request,
        "catalog/film_list.html",
        {
            "films": films,
            "total": films.count(),
            "genres": Film.objects.order_by("genre").values_list("genre", flat=True).distinct(),
            "query": query,
            "current_genre": genre,
            "current_sort": sort,
        },
    )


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
    """Приём оценки фильма.

    Адрес: ``POST /films/<pk>/rate/``. Доступ: только авторизованные.
    Оценка сохраняется в модель ``Rating``: повторная отправка формы
    обновляет уже существующую запись пользователя.
    """
    film = get_object_or_404(Film, pk=pk)
    form = RatingForm(request.POST)

    if form.is_valid():
        Rating.objects.update_or_create(
            user=request.user,
            film=film,
            defaults={
                "score": int(form.cleaned_data["score"]),
                "comment": form.cleaned_data["comment"],
            },
        )
        messages.success(request, "Оценка сохранена.")
    else:
        messages.error(request, "Проверьте оценку: нужен балл от 1 до 5.")

    return redirect("catalog:film_detail", pk=film.pk)


def register(request):
    """Регистрация нового пользователя.

    Адрес: ``GET/POST /accounts/register/``. Доступ: анонимные посетители.
    После успешной регистрации пользователь сразу входит в систему.
    """
    if request.user.is_authenticated:
        return redirect("catalog:film_list")

    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Учётная запись создана, вы вошли в систему.")
        return redirect("catalog:film_list")

    return render(request, "catalog/register.html", {"form": form})


@login_required
def profile(request):
    """Личный кабинет: фильмы, которые оценил текущий пользователь.

    Адрес: ``GET /accounts/profile/``. Доступ: только авторизованные.
    """
    ratings = request.user.ratings.select_related("film")
    return render(request, "catalog/profile.html", {"ratings": ratings})
