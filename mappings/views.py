"""Views for managing patient-doctor mappings."""

from django.db import IntegrityError
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core.exceptions import ConflictError
from patients.models import Patient

from .models import PatientDoctorMapping
from .serializers import (
    PatientAssignedDoctorSerializer,
    PatientDoctorMappingSerializer,
)


class MappingListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/mappings/ — list mappings for the authenticated user's patients.
    POST /api/mappings/ — assign a doctor to one of the authenticated user's patients.
    """

    serializer_class = PatientDoctorMappingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            PatientDoctorMapping.objects.filter(patient__created_by=self.request.user)
            .select_related("patient", "doctor", "assigned_by")
        )

    def perform_create(self, serializer):
        try:
            serializer.save(assigned_by=self.request.user)
        except IntegrityError as exc:
            raise ConflictError(
                "This doctor is already assigned to this patient."
            ) from exc


class MappingDetailView(APIView):
    """
    GET    /api/mappings/<patient_id>/ — list doctors assigned to that patient.
    DELETE /api/mappings/<id>/         — remove a mapping by its mapping ID.

    Both operations intentionally share /api/mappings/<int:pk>/ as specified in
    the API contract, dispatching based on HTTP method.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        patient = get_object_or_404(
            Patient,
            pk=pk,
            created_by=request.user,
        )
        mappings = (
            PatientDoctorMapping.objects.filter(patient=patient)
            .select_related("doctor")
            .order_by("-assigned_at")
        )
        serializer = PatientAssignedDoctorSerializer(mappings, many=True)
        return Response(
            {
                "patient_id": patient.id,
                "patient_name": patient.name,
                "count": mappings.count(),
                "doctors": serializer.data,
            },
            status=status.HTTP_200_OK,
        )

    def delete(self, request, pk):
        mapping = get_object_or_404(
            PatientDoctorMapping,
            pk=pk,
            patient__created_by=request.user,
        )
        mapping.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

