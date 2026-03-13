from django.contrib.auth.views import LogoutView
from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from users.views import PhoneLoginView, RegisterView, VerifyCodeView

app_name = "users"

urlpatterns = [
    path("login/", PhoneLoginView.as_view(template_name="phone_login.html"), name="login"),
    path("logout/", LogoutView.as_view(next_page="index"), name="logout"),
    path("register/", RegisterView.as_view(template_name="register.html"), name="register"),
    path("verify/", VerifyCodeView.as_view(), name="verify_code"),
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
]
