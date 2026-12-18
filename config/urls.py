"""Root URL configuration for the Healthcare Backend API."""

from django.contrib import admin
from django.urls import include, path

from core.views import health_check

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health_check, name="health-check"),
    path("api/auth/", include("users.urls")),
    path("api/patients/", include("patients.urls")),
    path("api/doctors/", include("doctors.urls")),
    path("api/mappings/", include("mappings.urls")),
]

handler400 = "core.views.bad_request_handler"
handler403 = "core.views.permission_denied_handler"
handler404 = "core.views.not_found_handler"
handler500 = "core.views.server_error_handler"

