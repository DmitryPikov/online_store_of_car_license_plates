from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import F, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import DeleteView, DetailView, ListView
from django.views.generic.edit import CreateView, UpdateView

from .forms import CarPlateForm
from .models import CarLicensePlate


class CarLicensePlateListView(ListView):
    """
    Представление для отображения списка автомобильных номеров.
    Для аутентифицированных пользователей показывает их собственные номера
    и оплаченные номера других пользователей.
    Для неаутентифицированных пользователей показывает только оплаченные номера.
    """

    model = CarLicensePlate
    template_name = "index.html"
    context_object_name = "object_list"

    def get_queryset(self):
        """
        Возвращает отфильтрованный queryset в зависимости от статуса аутентификации пользователя.
        """
        queryset = super().get_queryset()

        if self.request.user.is_authenticated:
            return queryset.filter(
                Q(owner=self.request.user) | (Q(is_paid=True) & ~Q(owner=self.request.user))
            ).order_by("-id")
        else:
            return queryset.filter(is_paid=True)


class CarLicensePlateCreateView(LoginRequiredMixin, CreateView):
    """
    Представление для создания нового автомобильного номера.
    Требует аутентификации пользователя. Автоматически устанавливает владельца
    и статус оплаты как False при создании.
    """

    model = CarLicensePlate
    form_class = CarPlateForm
    template_name = "car_license_plate_form.html"
    success_url = reverse_lazy("index")

    def form_valid(self, form):
        """
        Обрабатывает валидную форму, устанавливая владельца и статус оплаты.
        """

        letter1 = form.cleaned_data.get("letter1")
        number1 = form.cleaned_data.get("number1")
        number2 = form.cleaned_data.get("number2")
        number3 = form.cleaned_data.get("number3")
        letter2 = form.cleaned_data.get("letter2")
        letter3 = form.cleaned_data.get("letter3")
        region = form.cleaned_data.get("region")

        number = f"{letter1}{number1}{number2}{number3}{letter2}{letter3}"

        if CarLicensePlate.objects.filter(number=number, region=region).exists():
            form.add_error(None, f"Автомобильный номер {number} с регионом {region} уже существует")
            return self.form_invalid(form)

        form.instance.owner = self.request.user
        form.instance.is_paid = False
        self.object = form.save()

        return redirect("index")


class CarLicensePlateDetailView(LoginRequiredMixin, DetailView):
    """
    Представление для просмотра детальной информации автомобильного номера.
    """

    model = CarLicensePlate
    template_name = "car_license_detail.html"
    context_object_name = "object"

    def get(self, request, *args, **kwargs):
        self.object = self.get_object()
        CarLicensePlate.objects.filter(pk=self.object.pk).update(views=F("views") + 1)

        return super().get(request, *args, **kwargs)


class CarLicensePlatePay(View):
    """
    Представление для обработки оплаты автомобильного номера через Stripe.
    Создает сессию оплаты Stripe и перенаправляет пользователя на страницу оплаты.
    """

    def get(self, request, pk):
        """
        Обрабатывает GET запрос для создания сессии оплаты.
        """

        plate = get_object_or_404(CarLicensePlate, pk=pk, owner=request.user)

        import stripe
        from django.conf import settings

        stripe.api_key = settings.STRIPE_SECRET_KEY

        checkout_session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            line_items=[
                {
                    "price_data": {
                        "currency": "RUB",
                        "unit_amount": 10000,
                        "product_data": {
                            "name": f"Номер: {plate.number}{plate.region}",
                        },
                    },
                    "quantity": 1,
                }
            ],
            mode="payment",
            success_url=f"http://127.0.0.1:8000/car_license_plate/payment_success/{plate.id}/",
            cancel_url="http://127.0.0.1:8000/",
        )

        return redirect(checkout_session.url)


class PaymentSuccessView(View):
    """
    Представление для обработки успешной оплаты.
    Устанавливает статус оплаты для номера в True и отображает страницу успеха.
    """

    def get(self, request, pk):
        """
        Обрабатывает GET запрос после успешной оплаты.
        """

        from .models import CarLicensePlate

        plate = CarLicensePlate.objects.get(id=pk)
        plate.is_paid = True
        plate.save()

        return render(request, "payment_success.html")


class CarLicensePlateUpdateView(LoginRequiredMixin, UpdateView):
    """
    Представление для редактирования существующего автомобильного номера.
    Требует аутентификации пользователя. Позволяет редактировать только
    номера, принадлежащие текущему пользователю.
    """

    model = CarLicensePlate
    form_class = CarPlateForm
    template_name = "car_license_plate_form.html"
    success_url = reverse_lazy("index")


class CarLicensePlateDeleteView(DeleteView):
    """
    Представление для удаления автомобильного номера.
    Требует подтверждения удаления через отдельный шаблон.
    После успешного удаления перенаправляет на главную страницу.
    """

    model = CarLicensePlate
    template_name = "car_license_plate_confirm_delete.html"
    success_url = reverse_lazy("index")
