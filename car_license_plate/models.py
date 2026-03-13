from django.db import models

from users.models import User


class CarLicensePlate(models.Model):
    """
    Модель для хранения информации об автомобильных номерах.
    Каждый автомобильный номер связан с пользователем-владельцем и имеет
    статус оплаты. Номера могут быть созданы пользователями и становятся
    доступными для просмотра другими пользователями только после оплаты.
    """

    number = models.CharField(max_length=6, verbose_name="Номер")
    region = models.CharField(max_length=3, verbose_name="Регион")
    owner = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Владелец номера")
    price = models.IntegerField(max_length=6, default=0, verbose_name="Стоимость номера")
    is_paid = models.BooleanField(default=False, verbose_name="Оплачено")
    views = models.PositiveIntegerField(default=0, verbose_name="Просмотры")

    def __str__(self):
        """
        Возвращает строковое представление автомобильного номера.
        """

        return f"{self.number}{self.region}"

    class Meta:
        """
        Метаданные для модели CarLicensePlate.
        """

        verbose_name = "Автомобильный номер"
        verbose_name_plural = "Автомобильные номера"
