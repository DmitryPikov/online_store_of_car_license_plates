import logging
import random

from django import forms
from django.contrib.auth import login
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView

from users.forms import CustomUserCreationForm, PhoneNumberForm, VerifyCodeForm
from users.models import User

logger = logging.getLogger(__name__)


class RegisterView(CreateView):
    """
    Представление для регистрации новых пользователей.
    """

    model = User
    form_class = CustomUserCreationForm
    template_name = "register.html"
    success_url = reverse_lazy("users:login")
    password1 = None
    password2 = None

    class Meta:
        fields = ("phone_number", "username")
        widgets = {
            "phone_number": forms.TextInput(attrs={"placeholder": "+7XXXXXXXXXX"}),
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        verification_code = str(random.randint(1000, 9999))
        user.verification_code = verification_code
        user.set_unusable_password()

        if commit:
            user.save()
            logger.info(f"\n=== РЕГИСТРАЦИЯ ПОЛЬЗОВАТЕЛЯ ===")
            logger.info(f"Номер телефона: {user.phone_number}")
            logger.info(f"Имя пользователя: {user.username}")
            logger.info(f"Код подтверждения: {verification_code}")
            logger.info(f"==================================\n")

        return user


class PhoneLoginView(View):
    """
    Представление для ввода номера телефона и генерации кода.
    """

    template_name = "phone_login.html"

    def get(self, request):
        form = PhoneNumberForm()
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        form = PhoneNumberForm(request.POST)

        if form.is_valid():
            phone_number = form.cleaned_data["phone_number"]

            try:
                user = User.objects.get(phone_number=phone_number)

                verification_code = str(random.randint(1000, 9999))

                user.verification_code = verification_code
                user.save()

                request.session["verification_phone"] = phone_number

                logger.info(f"\n=== НОВЫЙ КОД ДЛЯ ВХОДА ===")
                logger.info(f"Номер телефона: {phone_number}")
                logger.info(f"Код подтверждения: {verification_code}")
                logger.info(f"===========================\n")

                return redirect("users:verify_code")

            except User.DoesNotExist:
                form.add_error("phone_number", "Пользователь с таким номером телефона не найден")

        return render(request, self.template_name, {"form": form})


class VerifyCodeView(View):
    """
    Представление для проверки кода подтверждения.
    """

    template_name = "verify_code.html"

    def get(self, request):
        if "verification_phone" not in request.session:
            return redirect("users:login_by_phone")

        form = VerifyCodeForm()
        phone_number = request.session.get("verification_phone")

        return render(request, self.template_name, {"form": form, "phone_number": phone_number})

    def post(self, request):
        form = VerifyCodeForm(request.POST)
        phone_number = request.session.get("verification_phone")

        if not phone_number:
            return redirect("users:login_by_phone")

        if form.is_valid():
            code = form.cleaned_data["code"]

            try:
                user = User.objects.get(phone_number=phone_number, verification_code=code)

                user.verification_code = None
                user.save()

                del request.session["verification_phone"]

                login(request, user)

                logger.info(f"\n=== УСПЕШНЫЙ ВХОД ===")
                logger.info(f"Номер телефона: {phone_number}")
                logger.info(f"=====================\n")

                return redirect("index")

            except User.DoesNotExist:
                form.add_error("code", "Неверный код подтверждения")

        return render(request, self.template_name, {"form": form, "phone_number": phone_number})
