from django.conf import settings
from django.db import models
from django.utils import timezone
from customers.models import Customer
from leads.models import Lead


class Activity(models.Model):
    class Type(models.TextChoices):
        TASK = "Task", "Task"
        CALL = "Call", "Call"
        MEETING = "Meeting", "Meeting"

    class Status(models.TextChoices):
        PENDING = "Pending", "Pending"
        COMPLETED = "Completed", "Completed"

    type = models.CharField(max_length=12, choices=Type.choices, default=Type.TASK)
    subject = models.CharField(max_length=200)
    due_date = models.DateTimeField()
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="activities")
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, null=True, blank=True, related_name="activities")
    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, null=True, blank=True, related_name="activities")

    @property
    def is_overdue(self):
        return self.status == self.Status.PENDING and self.due_date < timezone.now()

    def __str__(self):
        return self.subject
