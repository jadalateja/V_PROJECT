from django.conf import settings
from django.db import models
from customers.models import Customer


class Ticket(models.Model):
    class Priority(models.TextChoices):
        LOW = "Low", "Low"
        MEDIUM = "Medium", "Medium"
        HIGH = "High", "High"

    class Status(models.TextChoices):
        OPEN = "Open", "Open"
        IN_PROGRESS = "In Progress", "In Progress"
        RESOLVED = "Resolved", "Resolved"
        CLOSED = "Closed", "Closed"

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="tickets")
    title = models.CharField(max_length=180)
    description = models.TextField()
    priority = models.CharField(max_length=10, choices=Priority.choices, default=Priority.MEDIUM)
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.OPEN)
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="tickets")
    created_on = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class TicketHistory(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name="history")
    old_status = models.CharField(max_length=15, blank=True)
    new_status = models.CharField(max_length=15, choices=Ticket.Status.choices)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    changed_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-changed_on"]
