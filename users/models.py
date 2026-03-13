from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models


class User(AbstractUser):
    """
    Кастомная модель пользователя, расширяющая стандартную модель AbstractUser.
    Использует номер телефона в качестве основного идентификатора для аутентификации
    вместо стандартного username. Добавляет обязательные поля: email, username,
    имя, фамилию и номер телефона с валидацией формата.
    """

    email = models.EmailField(unique=True, verbose_name="Email", null=False, blank=False)
    username = models.CharField(unique=True, verbose_name="Никнейм", null=False, blank=False)
    first_name = models.CharField(verbose_name="Имя", null=False, blank=False)
    last_name = models.CharField(verbose_name="Фамилия", null=False, blank=False)
    phone_number = models.CharField(
        unique=True,
        max_length=12,
        validators=[RegexValidator(regex=r"^\+7(9\d{9})$", message="Номер должен быть в формате: +79991234567")],
        verbose_name="Номер телефона",
        null=False,
        blank=False,
    )
    verification_code = models.CharField(max_length=4, null=True, blank=True)

    USERNAME_FIELD = "phone_number"
    REQUIRED_FIELDS = ["email", "username"]

    class Meta:
        """
        Метаданные для модели User.
        """

        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        """
        Возвращает строковое представление пользователя.
        """

        return self.email
