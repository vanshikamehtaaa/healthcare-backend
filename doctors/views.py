"""Views for doctor CRUD operations (authenticated users only)."""

from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import Doctor
from .serializers import DoctorSerializer


class DoctorListCreateView(generics.ListCreateAPIView):
    """List all doctors or add a new doctor record."""

    queryset = Doctor.objects.all().select_related("created_by")
    serializer_class = DoctorSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class DoctorDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a specific doctor record."""

    queryset = Doctor.objects.all().select_related("created_by")
    serializer_class = DoctorSerializer
    permission_classes = [IsAuthenticated]

