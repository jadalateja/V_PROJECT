import csv
from io import StringIO
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse
from leads.models import Lead

User = get_user_model()


class ReportsTests(TestCase):
    @override_settings(DEBUG=False)
    def test_support_cannot_open_sales_reports(self):
        user = User.objects.create_user(username="helper", password="StrongPass123!", role=User.Role.SUPPORT)
        self.client.force_login(user)
        response = self.client.get(reverse("report_index"))
        self.assertEqual(response.status_code, 403)
        self.assertContains(response, "Access denied", status_code=403)

    def test_lead_csv_export_has_correct_data(self):
        admin = User.objects.create_user(username="admin", password="StrongPass123!", role=User.Role.ADMIN)
        Lead.objects.create(name="River Co", email="river@example.com", source=Lead.Source.REFERRAL)
        self.client.force_login(admin)
        response = self.client.get(reverse("export_csv", args=["leads"]))
        self.assertEqual(response.status_code, 200)
        rows = list(csv.reader(StringIO(response.content.decode("utf-8"))))
        self.assertEqual(rows[0], ["name", "email", "source", "status", "username", "created_on"])
        self.assertEqual(rows[1][0:3], ["River Co", "river@example.com", "Referral"])
