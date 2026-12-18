"""Tests for patient-doctor mapping APIs."""

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from doctors.models import Doctor
from patients.models import Patient

from .models import PatientDoctorMapping

User = get_user_model()


class MappingAPITests(APITestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(
            email="a@example.com", name="User A", password="StrongPassword!123"
        )
        self.user_b = User.objects.create_user(
            email="b@example.com", name="User B", password="StrongPassword!123"
        )
        self.patient_a = Patient.objects.create(
            name="Patient A",
            age=30,
            gender="male",
            phone="5551110000",
            created_by=self.user_a,
        )
        self.patient_b = Patient.objects.create(
            name="Patient B",
            age=45,
            gender="female",
            phone="5552220000",
            created_by=self.user_b,
        )
        self.doctor = Doctor.objects.create(
            name="Dr. House",
            specialization="Diagnostics",
            email="house@hospital.org",
            phone="5553330000",
            experience_years=20,
        )
        self.list_url = reverse("mappings:mapping-list-create")

    def test_unauthenticated_denied(self):
        self.assertEqual(self.client.get(self.list_url).status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_list_retrieve_and_delete_mapping(self):
        self.client.force_authenticate(user=self.user_a)

        create_resp = self.client.post(
            self.list_url,
            {"patient": self.patient_a.id, "doctor": self.doctor.id, "notes": "Initial consult"},
            format="json",
        )
        self.assertEqual(create_resp.status_code, status.HTTP_201_CREATED)
        mapping_id = create_resp.data["id"]

        # Duplicate mapping returns 409 Conflict
        dup_resp = self.client.post(
            self.list_url,
            {"patient": self.patient_a.id, "doctor": self.doctor.id},
            format="json",
        )
        self.assertEqual(dup_resp.status_code, status.HTTP_409_CONFLICT)
        self.assertFalse(dup_resp.data["success"])

        # List mappings returns only current user's patient mappings
        PatientDoctorMapping.objects.create(
            patient=self.patient_b, doctor=self.doctor, assigned_by=self.user_b
        )
        list_resp = self.client.get(self.list_url)
        self.assertEqual(list_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(list_resp.data["count"], 1)

        # GET /api/mappings/<patient_id>/ returns doctors assigned to that patient
        patient_doctors_url = reverse("mappings:mapping-detail", args=[self.patient_a.id])
        doctors_resp = self.client.get(patient_doctors_url)
        self.assertEqual(doctors_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(doctors_resp.data["patient_id"], self.patient_a.id)
        self.assertEqual(doctors_resp.data["count"], 1)
        self.assertEqual(doctors_resp.data["doctors"][0]["doctor"]["id"], self.doctor.id)

        # DELETE /api/mappings/<mapping_id>/ deletes mapping by mapping ID
        delete_url = reverse("mappings:mapping-detail", args=[mapping_id])
        del_resp = self.client.delete(delete_url)
        self.assertEqual(del_resp.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(PatientDoctorMapping.objects.filter(id=mapping_id).exists())

    def test_cross_user_mapping_access_blocked(self):
        mapping_b = PatientDoctorMapping.objects.create(
            patient=self.patient_b, doctor=self.doctor, assigned_by=self.user_b
        )
        self.client.force_authenticate(user=self.user_a)

        # Cannot assign doctor to another user's patient
        create_resp = self.client.post(
            self.list_url,
            {"patient": self.patient_b.id, "doctor": self.doctor.id},
            format="json",
        )
        self.assertEqual(create_resp.status_code, status.HTTP_400_BAD_REQUEST)

        # Cannot list doctors for another user's patient
        get_resp = self.client.get(reverse("mappings:mapping-detail", args=[self.patient_b.id]))
        self.assertEqual(get_resp.status_code, status.HTTP_404_NOT_FOUND)

        # Cannot delete another user's mapping
        del_resp = self.client.delete(reverse("mappings:mapping-detail", args=[mapping_b.id]))
        self.assertEqual(del_resp.status_code, status.HTTP_404_NOT_FOUND)

    def test_unmatched_route_returns_json_404(self):
        response = self.client.get("/api/nonexistent/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertFalse(response.json()["success"])

