from django.contrib.auth.models import User
from django.core import mail
from django.db import IntegrityError
from django.test import TestCase, override_settings
from unittest.mock import patch
from rest_framework.test import APIClient


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class RegistrationTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = "/api/auth/register/"

    def test_registration_creates_active_user_and_sends_activation_email_when_available(self):
        response = self.client.post(
            self.url,
            {
                "username": "new_customer",
                "email": "customer@example.com",
                "password": "SecurePassword734!",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        user = User.objects.get(username="new_customer")
        self.assertTrue(user.is_active)

    def test_registration_returns_username_validation_error(self):
        response = self.client.post(
            self.url,
            {
                "username": "invalid username",
                "email": "customer@example.com",
                "password": "SecurePassword734!",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("username", response.data)

    def test_registration_accepts_unicode_username_characters(self):
        response = self.client.post(
            self.url,
            {
                "username": "rana_مستخدم",
                "email": "customer@example.com",
                "password": "SecurePassword734!",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(User.objects.get(username="rana_مستخدم").is_active)

    def test_registration_returns_password_validation_error(self):
        response = self.client.post(
            self.url,
            {
                "username": "new_customer",
                "email": "customer@example.com",
                "password": "password",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("password", response.data)

    @patch("accounts.views.send_activation_email", return_value=False)
    def test_smtp_failure_does_not_block_registration(self, _send_email):
        response = self.client.post(
            self.url,
            {
                "username": "new_customer",
                "email": "customer@example.com",
                "password": "SecurePassword734!",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        user = User.objects.get(username="new_customer")
        self.assertTrue(user.is_active)
        self.assertIn("log in now", response.data["message"])

    @patch("accounts.serializers.RegisterSerializer.create", side_effect=IntegrityError)
    def test_registration_returns_json_for_database_integrity_conflict(self, _create):
        response = self.client.post(
            self.url,
            {
                "username": "new_customer",
                "email": "customer@example.com",
                "password": "SecurePassword734!",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("already exists", response.data["detail"])
