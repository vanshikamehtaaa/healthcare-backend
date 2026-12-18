"""Views for patient CRUD operations scoped to the authenticated creator."""

from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from core.permissions import IsCreator

from .models import Patient
from .serializers import PatientSerializer


class PatientListCreateView(generics.ListCreateAPIView):
    """List patients created by the current user or create a new patient."""

    serializer_class = PatientSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Patient.objects.filter(created_by=self.request.user).select_related("created_by")

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class PatientDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a patient owned by the current user."""

    serializer_class = PatientSerializer
    permission_classes = [IsAuthenticated, IsCreator]

    def get_queryset(self):
        # Scoped to the creator so other users' patient IDs cannot be enumerated.
        return Patient.objects.filter(created_by=self.request.user).select_related("created_by")

