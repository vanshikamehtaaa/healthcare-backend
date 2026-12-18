"""Django admin registration for Doctor records."""

from django.contrib import admin

from .models import Doctor


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "specialization",
        "email",
        "phone",
        "experience_years",
        "hospital",
        "created_at",
    )
    list_filter = ("specialization", "created_at")
    search_fields = ("name", "specialization", "email", "hospital")
    readonly_fields = ("created_at", "updated_at")

