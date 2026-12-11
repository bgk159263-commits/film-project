"""Настройка административной панели для моделей каталога."""

from django.contrib import admin
from django.db.models import Avg, Count

from .models import Film, Rating


class RatingInline(admin.TabularInline):
    """Оценки фильма прямо в карточке фильма."""

    model = Rating
    extra = 0
    fields = ("user", "score", "comment", "updated_at")
    readonly_fields = ("updated_at",)


@admin.register(Film)
class FilmAdmin(admin.ModelAdmin):
    """Фильмы каталога со средней оценкой и числом оценок в списке."""

    list_display = ("title", "release_year", "genre", "avg_score", "ratings_count", "created_at")
    list_filter = ("genre", "release_year")
    search_fields = ("title", "description")
    inlines = [RatingInline]

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return queryset.annotate(
            _avg=Avg("ratings__score"),
            _count=Count("ratings", distinct=True),
        )

    @admin.display(description="Средняя оценка", ordering="_avg")
    def avg_score(self, obj):
        return round(obj._avg, 2) if obj._avg is not None else "—"

    @admin.display(description="Оценок", ordering="_count")
    def ratings_count(self, obj):
        return obj._count


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    """Все оценки с фильтром по баллу."""

    list_display = ("film", "user", "score", "created_at", "updated_at")
    list_filter = ("score",)
    search_fields = ("film__title", "user__username", "comment")
    autocomplete_fields = ("film", "user")
