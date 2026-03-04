from django.contrib import admin

from car_license_plate.models import CarLicensePlate


@admin.register(CarLicensePlate)
class CarLicensePlateAdmin(admin.ModelAdmin):
    list_display = ("number", "region", "owner", "get_owner_full_name")

    def get_owner_full_name(self, obj):
        """Полное имя владельца"""
        if obj.owner:
            if obj.owner.first_name or obj.owner.last_name:
                return f"{obj.owner.first_name or ''} {obj.owner.last_name or ''}".strip()
            return obj.owner.email or obj.owner.username
        return "-"

    get_owner_full_name.short_description = "Владелец"
