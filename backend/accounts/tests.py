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

	def test_registration_creates_inactive_user_and_sends_activation_email(self):
		response = self.client.post(
			self.url,
			{
				"username": "new_customer",
				"email": "customer@example.com",
				"password": "SecurePassword734!",
			},
			format="json",
		)

		self.assertEqual(response.status_code, 200)
		user = User.objects.get(username="new_customer")
		self.assertFalse(user.is_active)
		self.assertEqual(len(mail.outbox), 1)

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

		self.assertEqual(response.status_code, 200)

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

	@patch("accounts.views.EmailMultiAlternatives.send", return_value=0)
	def test_registration_returns_clear_error_when_activation_email_fails(self, _send):
		response = self.client.post(
			self.url,
			{
				"username": "new_customer",
				"email": "customer@example.com",
				"password": "SecurePassword734!",
			},
			format="json",
		)

		self.assertEqual(response.status_code, 503)
		self.assertIn("activation email", response.data["detail"])
		self.assertFalse(User.objects.filter(username="new_customer").exists())

	@patch("accounts.views.EmailMultiAlternatives.send", side_effect=OSError("SMTP unavailable"))
	def test_registration_catches_email_exception_and_removes_inactive_user(self, _send):
		response = self.client.post(
			self.url,
			{
				"username": "new_customer",
				"email": "customer@example.com",
				"password": "SecurePassword734!",
			},
			format="json",
		)

		self.assertEqual(response.status_code, 503)
		self.assertIn("activation email", response.data["detail"])
		self.assertFalse(User.objects.filter(username="new_customer").exists())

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
