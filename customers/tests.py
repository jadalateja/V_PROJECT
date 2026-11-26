from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Customer


User = get_user_model()


class CustomerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="exec", password="StrongPass123!", role=User.Role.EXECUTIVE)

    def test_missing_company_name_is_validation_error_and_saves_nothing(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("customer_create"), {"industry": "Technology", "city": "Austin"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "This field is required.")
        self.assertEqual(Customer.objects.count(), 0)

    def test_search_by_city_only_returns_matching_customers(self):
        Customer.objects.create(company_name="North", city="Austin")
        Customer.objects.create(company_name="South", city="Boston")
        self.client.force_login(self.user)
        response = self.client.get(reverse("customer_list"), {"city": "Austi"})
        self.assertContains(response, "North")
        self.assertNotContains(response, "South")
