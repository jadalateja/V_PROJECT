from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from opportunities.models import Opportunity
from .models import Lead

User = get_user_model()


class LeadConversionTests(TestCase):
    def test_qualified_lead_converts_to_linked_opportunity(self):
        user = User.objects.create_user(username="seller", password="StrongPass123!", role=User.Role.EXECUTIVE)
        lead = Lead.objects.create(name="Acme", status=Lead.Status.NEW, assigned_to=user)
        self.client.force_login(user)
        qualified_response = self.client.post(reverse("lead_edit", args=[lead.pk]), {
            "name": lead.name, "email": lead.email, "source": lead.source,
            "status": Lead.Status.QUALIFIED, "assigned_to": user.pk,
        })
        self.assertEqual(qualified_response.status_code, 302)
        response = self.client.post(reverse("lead_convert", args=[lead.pk]))
        self.assertEqual(response.status_code, 302)
        lead.refresh_from_db()
        opportunity = Opportunity.objects.get(lead=lead)
        self.assertEqual(lead.status, Lead.Status.CONVERTED)
        self.assertEqual(opportunity.stage, Opportunity.Stage.QUALIFIED)
        self.assertEqual(opportunity.owner, user)
