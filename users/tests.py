"""Tests for user registration, login, and JWT token refresh."""

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class AuthAPITests(APITestCase):
    def setUp(self):
        self.register_url = reverse("users:register")
        self.login_url = reverse("users:login")
        self.refresh_url = reverse("users:token-refresh")
        self.valid_payload = {
            "name": "Alice Smith",
            "email": "Alice@Example.com",
            "password": "StrongPassword!123",
        }

    def test_register_success(self):
        response = self.client.post(self.register_url, self.valid_payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(response.data["success"])
        self.assertEqual(response.data["user"]["email"], "alice@example.com")
        self.assertNotIn("password", response.data["user"])

        user = User.objects.get(email="alice@example.com")
        self.assertTrue(user.check_password("StrongPassword!123"))

    def test_register_duplicate_email_case_insensitive(self):
        User.objects.create_user(
            email="alice@example.com",
            name="Alice",
            password="StrongPassword!123",
        )
        response = self.client.post(self.register_url, self.valid_payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data["success"])
        self.assertEqual(response.data["error"]["status_code"], 400)
        self.assertIn("email", response.data["error"]["details"])

    def test_register_weak_password_fails(self):
        payload = {**self.valid_payload, "password": "123"}
        response = self.client.post(self.register_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data["success"])
        self.assertIn("password", response.data["error"]["details"])

    def test_login_success_and_refresh(self):
        User.objects.create_user(
            email="alice@example.com",
            name="Alice Smith",
            password="StrongPassword!123",
        )
        response = self.client.post(
            self.login_url,
            {"email": "ALICE@example.com", "password": "StrongPassword!123"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.assertEqual(response.data["user"]["email"], "alice@example.com")

        refresh_resp = self.client.post(
            self.refresh_url,
            {"refresh": response.data["refresh"]},
            format="json",
        )
        self.assertEqual(refresh_resp.status_code, status.HTTP_200_OK)
        self.assertIn("access", refresh_resp.data)

    def test_login_invalid_credentials(self):
        User.objects.create_user(
            email="alice@example.com",
            name="Alice Smith",
            password="StrongPassword!123",
        )
        response = self.client.post(
            self.login_url,
            {"email": "alice@example.com", "password": "WrongPassword!"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertFalse(response.data["success"])
        self.assertEqual(response.data["error"]["status_code"], 401)

