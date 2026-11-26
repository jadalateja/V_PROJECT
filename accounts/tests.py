from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class AuthenticationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="seller", password="StrongPass123!", role=User.Role.EXECUTIVE)

    def test_valid_login_reaches_dashboard(self):
        response = self.client.post(reverse("login"), {"username": "seller", "password": "StrongPass123!"}, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Your CRM overview")

    def test_wrong_password_shows_error(self):
        response = self.client.post(reverse("login"), {"username": "seller", "password": "wrong"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "incorrect")
