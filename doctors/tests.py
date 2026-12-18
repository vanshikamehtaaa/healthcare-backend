"""Tests for doctor CRUD APIs."""

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Doctor

User = get_user_model()


class DoctorAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="user@example.com", name="Staff", password="StrongPassword!123"
        )
        self.list_url = reverse("doctors:doctor-list-create")
        self.payload = {
            "name": "Sarah Connor",
            "specialization": "Cardiology",
            "email": "Sarah.Connor@Hospital.org",
            "phone": "+1 555 222 3333",
            "experience_years": 12,
            "hospital": "City General Hospital",
        }

    def test_unauthenticated_denied(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_crud_flow(self):
        self.client.force_authenticate(user=self.user)

        create_resp = self.client.post(self.list_url, self.payload, format="json")
        self.assertEqual(create_resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(create_resp.data["email"], "sarah.connor@hospital.org")
        doctor_id = create_resp.data["id"]

        list_resp = self.client.get(self.list_url)
        self.assertEqual(list_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(list_resp.data["count"], 1)

        detail_url = reverse("doctors:doctor-detail", args=[doctor_id])
        self.assertEqual(self.client.get(detail_url).status_code, status.HTTP_200_OK)

        update_resp = self.client.put(
            detail_url,
            {**self.payload, "experience_years": 13},
            format="json",
        )
        self.assertEqual(update_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(update_resp.data["experience_years"], 13)

        del_resp = self.client.delete(detail_url)
        self.assertEqual(del_resp.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Doctor.objects.filter(id=doctor_id).exists())

    def test_duplicate_email_rejected_case_insensitive(self):
        Doctor.objects.create(
            name="Existing",
            specialization="Neurology",
            email="sarah.connor@hospital.org",
            phone="5550009999",
            experience_years=5,
        )
        self.client.force_authenticate(user=self.user)
        response = self.client.post(self.list_url, self.payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data["success"])
        self.assertIn("email", response.data["error"]["details"])

