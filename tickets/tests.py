from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from customers.models import Customer
from .models import Ticket, TicketHistory

User = get_user_model()


class TicketHistoryTests(TestCase):
    def test_status_change_creates_history(self):
        support = User.objects.create_user(username="support", password="StrongPass123!", role=User.Role.SUPPORT)
        customer = Customer.objects.create(company_name="Acme")
        ticket = Ticket.objects.create(customer=customer, title="Problem", description="Details", assigned_to=support)
        self.client.force_login(support)
        response = self.client.post(reverse("ticket_edit", args=[ticket.pk]), {
            "customer": customer.pk, "title": ticket.title, "description": ticket.description,
            "priority": ticket.priority, "status": Ticket.Status.IN_PROGRESS, "assigned_to": support.pk,
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(TicketHistory.objects.filter(ticket=ticket, old_status=Ticket.Status.OPEN, new_status=Ticket.Status.IN_PROGRESS).count(), 1)
