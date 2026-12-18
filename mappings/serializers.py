"""Serializers for patient-doctor mappings."""

from rest_framework import serializers

from core.exceptions import ConflictError
from doctors.serializers import DoctorSerializer
from patients.models import Patient

from .models import PatientDoctorMapping


class PatientDoctorMappingSerializer(serializers.ModelSerializer):
    """Serializer for creating and listing patient-doctor mappings."""

    patient_name = serializers.ReadOnlyField(source="patient.name")
    doctor_name = serializers.ReadOnlyField(source="doctor.name")
    doctor_specialization = serializers.ReadOnlyField(source="doctor.specialization")
    assigned_by = serializers.ReadOnlyField(source="assigned_by.id")

    class Meta:
        model = PatientDoctorMapping
        fields = (
            "id",
            "patient",
            "patient_name",
            "doctor",
            "doctor_name",
            "doctor_specialization",
            "notes",
            "assigned_by",
            "assigned_at",
        )
        read_only_fields = (
            "id",
            "patient_name",
            "doctor_name",
            "doctor_specialization",
            "assigned_by",
            "assigned_at",
        )
        # Handled explicitly in validate() to return a clean 409 Conflict JSON error.
        validators = []

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get("request")
        if request is not None and request.user.is_authenticated:
            self.fields["patient"].queryset = Patient.objects.filter(
                created_by=request.user
            )

    def validate(self, attrs):
        patient = attrs.get("patient")
        doctor = attrs.get("doctor")
        if patient and doctor:
            if PatientDoctorMapping.objects.filter(
                patient=patient, doctor=doctor
            ).exists():
                raise ConflictError(
                    "This doctor is already assigned to this patient."
                )
        return attrs


class PatientAssignedDoctorSerializer(serializers.ModelSerializer):
    """Represents a doctor assignment returned for a specific patient."""

    mapping_id = serializers.ReadOnlyField(source="id")
    doctor = DoctorSerializer(read_only=True)

    class Meta:
        model = PatientDoctorMapping
        fields = ("mapping_id", "patient", "doctor", "notes", "assigned_at")
        read_only_fields = fields

