from unittest.mock import MagicMock, patch

from django.core.exceptions import ValidationError
from django.test import Client, TestCase
from django.urls import reverse

from car_license_plate.forms import CarPlateForm
from car_license_plate.models import CarLicensePlate
from users.models import User


class UserModelTest(TestCase):
    """Тесты для модели пользователя"""

    def setUp(self):
        self.user_data = {
            "email": "test@example.com",
            "username": "testuser",
            "first_name": "Тест",
            "last_name": "Тестов",
            "phone_number": "+79991234567",
            "password": "testpass123",
        }

    def test_create_user(self):
        """Тест создания пользователя"""
        user = User.objects.create_user(**self.user_data)

        self.assertEqual(user.email, "test@example.com")
        self.assertEqual(user.username, "testuser")
        self.assertEqual(user.first_name, "Тест")
        self.assertEqual(user.last_name, "Тестов")
        self.assertEqual(user.phone_number, "+79991234567")
        self.assertTrue(user.check_password("testpass123"))
        self.assertEqual(str(user), "test@example.com")

    def test_user_with_invalid_phone_number(self):
        """Тест валидации номера телефона"""
        invalid_phone_data = self.user_data.copy()
        invalid_phone_data["phone_number"] = "89991234567"  # Неправильный формат

        with self.assertRaises(ValidationError):
            user = User(**invalid_phone_data)
            user.full_clean()


class CarLicensePlateViewsTest(TestCase):
    """Тесты для представлений автомобильных номеров"""

    def setUp(self):
        CarLicensePlate.objects.all().delete()
        self.client = Client()
        self.user = User.objects.create_user(
            email="user@example.com",
            username="testuser",
            password="testpass123",
            first_name="Иван",
            last_name="Иванов",
            phone_number="+79991234567",
        )

        self.other_user = User.objects.create_user(
            email="other@example.com",
            username="otheruser",
            password="testpass123",
            first_name="Петр",
            last_name="Петров",
            phone_number="+79997654321",
        )

        self.plate1 = CarLicensePlate.objects.create(number="A123BC", region="777", owner=self.user, is_paid=False)

        self.plate2 = CarLicensePlate.objects.create(number="B456BE", region="99", owner=self.user, is_paid=True)

        self.other_plate = CarLicensePlate.objects.create(
            number="C789CC", region="777", owner=self.other_user, is_paid=True
        )

    def test_index_view_authenticated(self):
        """Тест главной страницы для авторизованного пользователя"""
        self.client.login(phone_number="+79991234567", password="testpass123")
        response = self.client.get(reverse("index"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "index.html")

        plates = response.context["object_list"]
        self.assertIn(self.plate1, plates)
        self.assertIn(self.plate2, plates)
        self.assertIn(self.other_plate, plates)

    def test_index_view_unauthenticated(self):
        """Тест главной страницы для неавторизованного пользователя"""
        response = self.client.get(reverse("index"))

        self.assertEqual(response.status_code, 200)

        plates = response.context["object_list"]
        self.assertNotIn(self.plate1, plates)
        self.assertIn(self.plate2, plates)
        self.assertIn(self.other_plate, plates)

    def test_create_view(self):
        """Тест создания нового номера"""
        self.client.login(phone_number="+79991234567", password="testpass123")

        plate_data = {
            "letter1": "A",
            "number1": "1",
            "number2": "2",
            "number3": "3",
            "letter2": "C",
            "letter3": "C",
            "region": "777",
        }

        response = self.client.post(reverse("car_license_plate:create"), plate_data)

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse("index"))

        new_plate = CarLicensePlate.objects.get(number="A123BC", region="777")
        self.assertEqual(new_plate.owner, self.user)
        self.assertFalse(new_plate.is_paid)

        response = self.client.get(reverse("index"))
        plates = response.context["object_list"]
        self.assertIn(new_plate, plates)

    def test_update_view(self):
        """Тест редактирования номера"""
        # Логинимся
        login_successful = self.client.login(phone_number="+79991234567", password="testpass123")
        self.assertTrue(login_successful)

        update_data = {
            "letter1": "X",
            "number1": "1",
            "number2": "2",
            "number3": "3",
            "letter2": "Y",
            "letter3": "Y",
            "region": "99",
        }

        response = self.client.post(
            reverse("car_license_plate:license_plate_update", args=[self.plate2.pk]), update_data
        )

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse("index"))

        self.plate2.refresh_from_db()

        expected_number = "X123YY"
        self.assertEqual(self.plate2.number, expected_number)
        self.assertEqual(self.plate2.region, "99")

    def test_delete_view(self):
        """Тест удаления номера"""
        self.client.login(phone_number="+79991234567", password="testpass123")

        response = self.client.post(reverse("car_license_plate:license_plate_delete", kwargs={"pk": self.plate1.pk}))

        self.assertRedirects(response, reverse("index"))

        with self.assertRaises(CarLicensePlate.DoesNotExist):
            CarLicensePlate.objects.get(pk=self.plate1.pk)

    @patch("stripe.checkout.Session.create")
    def test_payment_view(self, mock_stripe_create):
        """Тест создания оплаты через Stripe"""
        self.client.login(phone_number="+79991234567", password="testpass123")

        mock_session = MagicMock()
        mock_session.url = "https://checkout.stripe.com/test"
        mock_stripe_create.return_value = mock_session

        response = self.client.get(reverse("car_license_plate:license_plate_pay", kwargs={"pk": self.plate1.pk}))

        self.assertRedirects(response, "https://checkout.stripe.com/test", fetch_redirect_response=False)

        mock_stripe_create.assert_called_once()
        call_kwargs = mock_stripe_create.call_args[1]
        self.assertEqual(call_kwargs["payment_method_types"], ["card"])
        self.assertEqual(call_kwargs["mode"], "payment")

    def test_payment_success_view(self):
        """Тест обработки успешной оплаты"""
        self.client.login(username="user@example.com", password="testpass123")

        self.assertFalse(self.plate1.is_paid)

        response = self.client.get(reverse("car_license_plate:payment_success", kwargs={"pk": self.plate1.pk}))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "payment_success.html")

        updated_plate = CarLicensePlate.objects.get(pk=self.plate1.pk)
        self.assertTrue(updated_plate.is_paid)


class CarPlateFormTest(TestCase):
    """Тесты для формы автомобильного номера"""

    def test_valid_form(self):
        """Тест валидной формы"""
        form_data = {
            "letter1": "A",
            "number1": "1",
            "number2": "2",
            "number3": "3",
            "letter2": "B",
            "letter3": "C",
            "region": "777",
        }
        form = CarPlateForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_invalid_form_empty(self):
        """Тест пустой формы"""
        form = CarPlateForm(data={})
        self.assertFalse(form.is_valid())
        self.assertEqual(len(form.errors), 7)

    def test_invalid_number_format(self):
        """Тест неверного формата номера"""
        form_data = {
            "letter1": "1",
            "number1": "A",
            "number2": "2",
            "number3": "3",
            "letter2": "B",
            "letter3": "C",
            "region": "777",
        }

        form = CarPlateForm(data=form_data)

        self.assertFalse(form.is_valid())

        self.assertIn("letter1", form.errors)
        self.assertIn("number1", form.errors)
