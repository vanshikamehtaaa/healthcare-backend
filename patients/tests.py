"""Tests for patient CRUD APIs and creator-based isolation."""

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Patient

User = get_user_model()


class PatientAPITests(APITestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(
            email="a@example.com", name="User A", password="StrongPassword!123"
        )
        self.user_b = User.objects.create_user(
            email="b@example.com", name="User B", password="StrongPassword!123"
        )
        self.list_url = reverse("patients:patient-list-create")
        self.payload = {
            "name": "John Doe",
            "age": 34,
            "gender": "male",
            "email": "john@example.com",
            "phone": "+1-555-123-4567",
            "address": "123 Main St",
            "medical_history": "No known allergies",
        }

    def test_unauthenticated_denied(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertFalse(response.data["success"])

    def test_create_and_list_only_own_patients(self):
        Patient.objects.create(
            name="Other User Patient",
            age=40,
            gender="female",
            phone="5550001111",
            created_by=self.user_b,
        )
        self.client.force_authenticate(user=self.user_a)
        create_resp = self.client.post(self.list_url, self.payload, format="json")
        self.assertEqual(create_resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(create_resp.data["created_by"], self.user_a.id)

        list_resp = self.client.get(self.list_url)
        self.assertEqual(list_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(list_resp.data["count"], 1)
        self.assertEqual(list_resp.data["results"][0]["name"], "John Doe")

    def test_retrieve_update_delete_own_patient(self):
        patient = Patient.objects.create(
            name="Jane Doe",
            age=29,
            gender="female",
            phone="5551112222",
            created_by=self.user_a,
        )
        url = reverse("patients:patient-detail", args=[patient.id])
        self.client.force_authenticate(user=self.user_a)

        get_resp = self.client.get(url)
        self.assertEqual(get_resp.status_code, status.HTTP_200_OK)

        put_resp = self.client.put(
            url,
            {**self.payload, "name": "Jane Updated", "age": 30, "gender": "female"},
            format="json",
        )
        self.assertEqual(put_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(put_resp.data["name"], "Jane Updated")

        del_resp = self.client.delete(url)
        self.assertEqual(del_resp.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Patient.objects.filter(id=patient.id).exists())

    def test_cannot_access_other_users_patient(self):
        patient_b = Patient.objects.create(
            name="Secret Patient",
            age=50,
            gender="other",
            phone="5559998888",
            created_by=self.user_b,
        )
        url = reverse("patients:patient-detail", args=[patient_b.id])
        self.client.force_authenticate(user=self.user_a)

        self.assertEqual(self.client.get(url).status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(
            self.client.put(url, self.payload, format="json").status_code,
            status.HTTP_404_NOT_FOUND,
        )
        self.assertEqual(self.client.delete(url).status_code, status.HTTP_404_NOT_FOUND)

    def test_invalid_age_and_phone_validation(self):
        self.client.force_authenticate(user=self.user_a)
        bad_payload = {**self.payload, "age": 200, "phone": "abc"}
        response = self.client.post(self.list_url, bad_payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data["success"])
        self.assertIn("age", response.data["error"]["details"])
        self.assertIn("phone", response.data["error"]["details"])

