"""URL routes for patient-doctor mapping endpoints."""

from django.urls import path

from .views import MappingDetailView, MappingListCreateView

app_name = "mappings"

urlpatterns = [
    path("", MappingListCreateView.as_view(), name="mapping-list-create"),
    path("<int:pk>/", MappingDetailView.as_view(), name="mapping-detail"),
]

