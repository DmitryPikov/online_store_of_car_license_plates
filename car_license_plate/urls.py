from django.urls import path

from car_license_plate.views import (CarLicensePlateCreateView, CarLicensePlateDeleteView, CarLicensePlateDetailView,
                                     CarLicensePlatePay, CarLicensePlateUpdateView, PaymentSuccessView)

app_name = "car_license_plate"

urlpatterns = [
    path("create/", CarLicensePlateCreateView.as_view(), name="create"),
    path("update/<int:pk>/", CarLicensePlateUpdateView.as_view(), name="license_plate_update"),
    path("detail/<int:pk>/", CarLicensePlateDetailView.as_view(), name="car_license_plate_detail"),
    path("delete/<int:pk>/", CarLicensePlateDeleteView.as_view(), name="license_plate_delete"),
    path("pay/<int:pk>/", CarLicensePlatePay.as_view(), name="license_plate_pay"),
    path("payment_success/<int:pk>/", PaymentSuccessView.as_view(), name="payment_success"),
]
