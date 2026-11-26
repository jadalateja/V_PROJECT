from django.conf import settings
from django.db import models


class Lead(models.Model):
    class Source(models.TextChoices):
        WEBSITE = "Website", "Website"
        REFERRAL = "Referral", "Referral"
        CAMPAIGN = "Campaign", "Campaign"
        OTHER = "Other", "Other"

    class Status(models.TextChoices):
        NEW = "New", "New"
        CONTACTED = "Contacted", "Contacted"
        QUALIFIED = "Qualified", "Qualified"
        LOST = "Lost", "Lost"
        CONVERTED = "Converted", "Converted"

    name = models.CharField(max_length=160)
    email = models.EmailField(blank=True)
    source = models.CharField(max_length=20, choices=Source.choices, default=Source.OTHER)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW)
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="leads")
    created_on = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
