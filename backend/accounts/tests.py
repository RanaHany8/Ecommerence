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

		self.assertEqual(response.status_code, 201)
		user = User.objects.get(username="new_customer")
		self.assertFalse(user.is_active)
		self.assertEqual(len(mail.outbox), 1)
		self.assertIn("http://localhost:4200/activate/", mail.outbox[0].body)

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

	@patch("accounts.emails.EmailMultiAlternatives.send", return_value=0)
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

		self.assertEqual(response.status_code, 201)
		self.assertIn("Resend activation email", response.data["message"])
		user = User.objects.get(username="new_customer")
		self.assertFalse(user.is_active)

	@patch("accounts.emails.EmailMultiAlternatives.send", side_effect=OSError("SMTP unavailable"))
	def test_registration_keeps_inactive_user_when_email_delivery_throws(self, _send):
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
		self.assertIn("Resend activation email", response.data["message"])
		user = User.objects.get(username="new_customer")
		self.assertFalse(user.is_active)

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

	@patch("accounts.views.send_activation_email", return_value=True)
	def test_resend_activation_retries_for_inactive_account(self, send_email):
		user = User.objects.create_user(
			username="pending_customer",
			email="customer@example.com",
			password="SecurePassword734!",
			is_active=False,
		)

		response = self.client.post(
			"/api/auth/resend-activation/",
			{"email": user.email},
			format="json",
		)

		self.assertEqual(response.status_code, 200)
		send_email.assert_called_once_with(user)
		self.assertIn("If an inactive account", response.data["message"])

	@patch("accounts.views.send_activation_email")
	def test_resend_activation_does_not_disclose_unknown_address(self, send_email):
		response = self.client.post(
			"/api/auth/resend-activation/",
			{"email": "unknown@example.com"},
			format="json",
		)

		self.assertEqual(response.status_code, 200)
		send_email.assert_not_called()
		self.assertIn("If an inactive account", response.data["message"])

	@patch("accounts.views.send_activation_email", return_value=False)
	def test_failed_resend_keeps_pending_account_and_uses_generic_response(self, _send_email):
		user = User.objects.create_user(
			username="pending_customer",
			email="customer@example.com",
			password="SecurePassword734!",
			is_active=False,
		)

		response = self.client.post(
			"/api/auth/resend-activation/",
			{"email": user.email},
			format="json",
		)

		self.assertEqual(response.status_code, 200)
		self.assertFalse(User.objects.get(pk=user.pk).is_active)
		self.assertIn("If an inactive account", response.data["message"])
