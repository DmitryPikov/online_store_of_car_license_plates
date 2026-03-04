from django.urls import reverse_lazy
from django.views.generic import CreateView

from users.forms import CustomUserCreationForm


class RegisterView(CreateView):
    """
    Представление для регистрации новых пользователей.
    """

    template_name = "register.html"
    form_class = CustomUserCreationForm
    success_url = reverse_lazy("index")
