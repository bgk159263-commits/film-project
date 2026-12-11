"""Формы приложения: оценка фильма и регистрация пользователя.

Формы — заготовки для прототипов представлений: правила проверки данных
уже описаны, сохранение появится в следующих заданиях.
"""

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Rating


class RatingForm(forms.ModelForm):
    """Оценка фильма: балл от 1 до 5 и необязательный отзыв."""

    # Список баллов задан явно: у стандартного поля с choices появляется
    # пустой вариант «---------», который в виде радиокнопок выглядит лишним.
    score = forms.ChoiceField(
        label="Оценка",
        choices=[(value, str(value)) for value in range(1, 6)],
        widget=forms.RadioSelect(),
        error_messages={"required": "Выберите балл от 1 до 5."},
    )

    class Meta:
        model = Rating
        fields = ("score", "comment")
        widgets = {
            "comment": forms.Textarea(
                attrs={
                    "rows": 3,
                    "placeholder": "Короткий отзыв о фильме (необязательно)",
                }
            ),
        }


class RegisterForm(UserCreationForm):
    """Регистрация нового пользователя: логин, почта и пароль."""

    email = forms.EmailField(
        label="Электронная почта",
        required=False,
        help_text="Необязательное поле.",
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")
