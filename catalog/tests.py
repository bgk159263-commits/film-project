"""Тесты маршрутов, доступности страниц и прототипов представлений."""

from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import resolve, reverse

from .models import Film, Rating


class CatalogPagesTests(TestCase):
    """Проверяет, что у каждой страницы есть рабочий маршрут и ответ."""

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("viewer", password="Viewer12345")
        cls.film = Film.objects.create(
            title="Начало",
            description="Сон во сне.",
            release_year=2010,
            genre="Фантастика",
        )
        cls.second = Film.objects.create(title="Матрица", release_year=1999, genre="Фантастика")
        cls.drama = Film.objects.create(title="Дурак", release_year=2014, genre="Драма")

    # --- маршруты ---------------------------------------------------------
    def test_named_routes_resolve(self):
        self.assertEqual(resolve("/").view_name, "catalog:film_list")
        self.assertEqual(resolve("/films/1/").view_name, "catalog:film_detail")
        self.assertEqual(resolve("/films/1/rate/").view_name, "catalog:rate_film")
        self.assertEqual(resolve("/accounts/register/").view_name, "catalog:register")
        self.assertEqual(resolve("/accounts/profile/").view_name, "catalog:profile")
        self.assertEqual(resolve("/accounts/login/").view_name, "login")

    def test_reverse_names(self):
        self.assertEqual(reverse("catalog:film_list"), "/")
        self.assertEqual(reverse("catalog:film_detail", args=[42]), "/films/42/")
        self.assertEqual(reverse("catalog:rate_film", args=[42]), "/films/42/rate/")
        self.assertEqual(reverse("login"), "/accounts/login/")
        self.assertEqual(reverse("logout"), "/accounts/logout/")

    # --- главная страница -------------------------------------------------
    def test_film_list_is_public(self):
        response = self.client.get(reverse("catalog:film_list"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "catalog/film_list.html")
        self.assertContains(response, "Начало")
        self.assertContains(response, "Матрица")

    def test_film_list_shows_average_score(self):
        Rating.objects.create(user=self.user, film=self.film, score=4)
        response = self.client.get(reverse("catalog:film_list"))
        self.assertEqual(response.context["films"].get(pk=self.film.pk).avg_score, 4)

    # --- параметры запроса ------------------------------------------------
    def test_film_list_filters_by_genre(self):
        response = self.client.get(reverse("catalog:film_list"), {"genre": "Драма"})
        films = list(response.context["films"])
        self.assertEqual([film.title for film in films], ["Дурак"])
        self.assertEqual(response.context["current_genre"], "Драма")

    def test_film_list_searches_by_query(self):
        response = self.client.get(reverse("catalog:film_list"), {"q": "Матрица"})
        self.assertEqual([film.title for film in response.context["films"]], ["Матрица"])

    def test_film_list_empty_result_shows_hint(self):
        response = self.client.get(reverse("catalog:film_list"), {"q": "нет такого фильма"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "ничего не найдено")

    def test_film_list_sorts_by_rating(self):
        Rating.objects.create(user=self.user, film=self.second, score=5)
        response = self.client.get(reverse("catalog:film_list"), {"sort": "rating"})
        self.assertEqual(list(response.context["films"])[0].title, "Матрица")

    def test_film_list_sorts_by_year(self):
        response = self.client.get(reverse("catalog:film_list"), {"sort": "year"})
        self.assertEqual(list(response.context["films"])[0].title, "Дурак")

    # --- страница фильма --------------------------------------------------
    def test_film_detail_is_public(self):
        response = self.client.get(reverse("catalog:film_detail", args=[self.film.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "catalog/film_detail.html")
        self.assertContains(response, "Сон во сне.")

    def test_film_detail_requires_login_hint_for_anonymous(self):
        response = self.client.get(reverse("catalog:film_detail", args=[self.film.pk]))
        self.assertContains(response, "войдите")

    def test_missing_film_returns_404(self):
        response = self.client.get(reverse("catalog:film_detail", args=[9999]))
        self.assertEqual(response.status_code, 404)

    def test_film_detail_shows_own_rating(self):
        Rating.objects.create(user=self.user, film=self.film, score=5, comment="Сильный фильм")
        self.client.force_login(self.user)
        response = self.client.get(reverse("catalog:film_detail", args=[self.film.pk]))
        self.assertEqual(response.context["user_rating"].score, 5)
        self.assertContains(response, "Сильный фильм")

    # --- выставление оценки ----------------------------------------------
    def test_rate_requires_login(self):
        response = self.client.post(reverse("catalog:rate_film", args=[self.film.pk]), {"score": 5})
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response["Location"])

    def test_rate_accepts_post_only(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("catalog:rate_film", args=[self.film.pk]))
        self.assertEqual(response.status_code, 405)

    def test_rate_redirects_to_film_page(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("catalog:rate_film", args=[self.film.pk]),
            {"score": 4, "comment": "Хорошо"},
        )
        self.assertRedirects(response, reverse("catalog:film_detail", args=[self.film.pk]))

    def test_rate_rejects_score_out_of_range(self):
        self.client.force_login(self.user)
        for score in (0, 6):
            response = self.client.post(
                reverse("catalog:rate_film", args=[self.film.pk]), {"score": score}
            )
            self.assertEqual(response.status_code, 302)
        self.assertEqual(Rating.objects.count(), 0)

    def test_rate_saves_rating(self):
        self.client.force_login(self.user)
        self.client.post(
            reverse("catalog:rate_film", args=[self.film.pk]),
            {"score": 4, "comment": "Хорошо"},
        )
        rating = Rating.objects.get(user=self.user, film=self.film)
        self.assertEqual(rating.score, 4)
        self.assertEqual(rating.comment, "Хорошо")

    def test_rate_updates_existing_rating(self):
        Rating.objects.create(user=self.user, film=self.film, score=2)
        self.client.force_login(self.user)
        self.client.post(
            reverse("catalog:rate_film", args=[self.film.pk]),
            {"score": 5, "comment": "Передумал"},
        )
        ratings = Rating.objects.filter(user=self.user, film=self.film)
        self.assertEqual(ratings.count(), 1)
        self.assertEqual(ratings.get().score, 5)
        self.assertEqual(ratings.get().comment, "Передумал")

    # --- регистрация и профиль -------------------------------------------
    def test_register_page_is_public(self):
        response = self.client.get(reverse("catalog:register"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "catalog/register.html")

    def test_register_creates_user_and_logs_in(self):
        response = self.client.post(
            reverse("catalog:register"),
            {
                "username": "newuser",
                "email": "new@example.com",
                "password1": "StrongPass12345",
                "password2": "StrongPass12345",
            },
        )
        self.assertRedirects(response, reverse("catalog:film_list"))
        user = User.objects.get(username="newuser")
        self.assertEqual(user.email, "new@example.com")
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_register_rejects_mismatched_passwords(self):
        response = self.client.post(
            reverse("catalog:register"),
            {
                "username": "otheruser",
                "email": "",
                "password1": "StrongPass12345",
                "password2": "AnotherPass12345",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="otheruser").exists())

    def test_register_redirects_authenticated_user(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("catalog:register"))
        self.assertRedirects(response, reverse("catalog:film_list"))

    def test_profile_requires_login(self):
        response = self.client.get(reverse("catalog:profile"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response["Location"])

    def test_profile_lists_own_ratings(self):
        Rating.objects.create(user=self.user, film=self.film, score=3, comment="Нормально")
        self.client.force_login(self.user)
        response = self.client.get(reverse("catalog:profile"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Начало")
        self.assertContains(response, "Нормально")


class RatingModelTests(TestCase):
    """Ограничения модели «оценка»."""

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("critic", password="Critic12345")
        cls.film = Film.objects.create(title="Паразиты", release_year=2019, genre="Триллер")

    def test_one_rating_per_user_and_film(self):
        Rating.objects.create(user=self.user, film=self.film, score=4)
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Rating.objects.create(user=self.user, film=self.film, score=5)

    def test_average_score_is_calculated(self):
        other = User.objects.create_user("second", password="Second12345")
        Rating.objects.create(user=self.user, film=self.film, score=5)
        Rating.objects.create(user=other, film=self.film, score=3)
        self.assertEqual(self.film.average_score(), 4)

    def test_database_rejects_score_out_of_range(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Rating.objects.create(user=self.user, film=self.film, score=7)
