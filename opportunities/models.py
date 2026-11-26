from django.core.exceptions import ValidationError
from django.db import models
from customers.models import Customer
from leads.models import Lead


class Opportunity(models.Model):
    class Stage(models.TextChoices):
        PROSPECTING = "Prospecting", "Prospecting"
        QUALIFIED = "Qualified", "Qualified"
        PROPOSAL = "Proposal", "Proposal"
        NEGOTIATION = "Negotiation", "Negotiation"
        WON = "Won", "Won"
        LOST = "Lost", "Lost"

    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, blank=True, related_name="opportunities")
    lead = models.OneToOneField(Lead, on_delete=models.SET_NULL, null=True, blank=True, related_name="opportunity")
    stage = models.CharField(max_length=20, choices=Stage.choices, default=Stage.PROSPECTING)
    expected_value = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    close_date = models.DateField(null=True, blank=True)
    lost_reason = models.TextField(blank=True)
    owner = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="opportunities")

    def clean(self):
        if self.stage == self.Stage.LOST and not self.lost_reason.strip():
            raise ValidationError({"lost_reason": "A reason is required for lost opportunities."})

    def __str__(self):
        return str(self.customer or self.lead or "Opportunity #%s" % self.pk)
