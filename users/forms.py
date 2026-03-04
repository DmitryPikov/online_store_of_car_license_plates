from django.contrib.auth.forms import UserCreationForm

from users.models import User


class CustomUserCreationForm(UserCreationForm):
    """
    Кастомная форма для регистрации новых пользователей.
    """

    class Meta:
        model = User
        fields = ("email", "username", "first_name", "last_name", "phone_number")
