from django import forms

from users.models import User


class CustomUserCreationForm(forms.ModelForm):
    """
    Кастомная форма для регистрации новых пользователей без поля для пароля.
    """

    class Meta:
        model = User
        fields = ("email", "username", "first_name", "last_name", "phone_number")


class PhoneNumberForm(forms.Form):
    """
    Форма для ввода номера телефона.
    """

    phone_number = forms.CharField(
        max_length=12,
        label="Номер телефона",
        widget=forms.TextInput(attrs={"placeholder": "+7XXXXXXXXXX", "class": "form-control"}),
    )


class VerifyCodeForm(forms.Form):
    """
    Форма для ввода кода подтверждения.
    """

    code = forms.CharField(
        max_length=4,
        min_length=4,
        label="Код подтверждения",
        widget=forms.TextInput(attrs={"pattern": "[0-9]{4}", "title": "Введите 4 цифры"}),
    )
