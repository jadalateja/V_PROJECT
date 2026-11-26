from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from accounts.models import User
from activities.models import Activity
from customers.models import Customer
from leads.models import Lead
from opportunities.models import Opportunity
from tickets.models import Ticket


class Command(BaseCommand):
    help = "Create repeatable sample CRM records and demo accounts."

    def handle(self, *args, **options):
        credentials = {
            "admin": ("ADMIN", "DemoAdmin123!"),
            "manager": ("MANAGER", "DemoManager123!"),
            "executive": ("EXECUTIVE", "DemoExec123!"),
            "support": ("SUPPORT", "DemoSupport123!"),
        }
        users = {}
        for username, (role, password) in credentials.items():
            user, _ = User.objects.get_or_create(
                username=username,
                defaults={"role": role, "email": username + "@example.com", "first_name": username.title()},
            )
            if user.role != role:
                user.role = role
            user.set_password(password)
            user.save(update_fields=["role", "password"])
            users[role] = user
            self.stdout.write("%s (%s): %s" % (role, username, password))

        executives = list(User.objects.filter(role=User.Role.EXECUTIVE))
        support = users[User.Role.SUPPORT]
        cities = ["Austin", "Boston", "Chicago", "Denver", "Seattle", "Miami"]
        industries = ["Technology", "Healthcare", "Finance", "Retail", "Manufacturing"]
        customers = []
        for i in range(1, 201):
            customer, _ = Customer.objects.get_or_create(
                company_name="Demo Customer %03d" % i,
                defaults={"industry": industries[i % len(industries)], "city": cities[i % len(cities)],
                          "phone": "+1-555-%04d" % i, "owner": executives[i % len(executives)]},
            )
            customers.append(customer)

        leads = []
        for i in range(1, 301):
            lead, _ = Lead.objects.get_or_create(
                name="Demo Lead %03d" % i,
                defaults={"email": "lead%03d@example.com" % i,
                          "source": list(Lead.Source.values)[i % len(Lead.Source.values)],
                          "status": list(Lead.Status.values)[i % len(Lead.Status.values)],
                          "assigned_to": executives[i % len(executives)]},
            )
            leads.append(lead)

        stages = list(Opportunity.Stage.values)
        for i in range(1, 31):
            lead = leads[i - 1]
            Opportunity.objects.get_or_create(
                lead=lead,
                defaults={"customer": customers[i - 1], "stage": stages[i % len(stages)],
                          "expected_value": 5000 + i * 275, "close_date": date.today() + timedelta(days=i * 3),
                          "lost_reason": "Customer selected another provider." if stages[i % len(stages)] == Opportunity.Stage.LOST else "",
                          "owner": lead.assigned_to},
            )

        for i in range(1, 101):
            ticket, created = Ticket.objects.get_or_create(
                title="Demo Ticket %03d" % i,
                defaults={"customer": customers[i - 1], "description": "Sample support request %03d." % i,
                          "priority": list(Ticket.Priority.values)[i % len(Ticket.Priority.values)],
                          "status": list(Ticket.Status.values)[i % len(Ticket.Status.values)], "assigned_to": support},
            )
            if created:
                from tickets.models import TicketHistory
                TicketHistory.objects.create(ticket=ticket, new_status=ticket.status, changed_by=support)

        for i in range(1, 51):
            Activity.objects.get_or_create(
                subject="Demo follow-up %02d" % i,
                defaults={"type": Activity.Type.TASK, "due_date": timezone.now() + timedelta(days=i - 25),
                          "status": Activity.Status.PENDING, "user": executives[i % len(executives)],
                          "customer": customers[i - 1]},
            )
        self.stdout.write(self.style.SUCCESS("Demo data ready: %s customers, %s leads, %s tickets." %
                                             (len(customers), len(leads), 100)))
