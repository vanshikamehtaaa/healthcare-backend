"""Serializers for patient records."""

from rest_framework import serializers

from .models import Patient


class PatientSerializer(serializers.ModelSerializer):
    """Full serializer for creating, reading, and updating patients."""

    created_by = serializers.ReadOnlyField(source="created_by.id")
    created_by_email = serializers.ReadOnlyField(source="created_by.email")

    class Meta:
        model = Patient
        fields = (
            "id",
            "name",
            "age",
            "gender",
            "email",
            "phone",
            "address",
            "medical_history",
            "created_by",
            "created_by_email",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_by", "created_by_email", "created_at", "updated_at")

    def validate_name(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Patient name cannot be blank.")
        return cleaned

    def validate_email(self, value):
        return value.strip().lower() if value else ""

    def validate_phone(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Phone number cannot be blank.")
        return cleaned

