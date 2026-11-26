from django import forms
from accounts.models import User
from customers.models import Customer
from crm_project.forms import BootstrapFormMixin
from .models import Opportunity


class OpportunityForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Opportunity
        fields = ("customer", "stage", "expected_value", "close_date", "lost_reason")
        widgets = {"close_date": forms.DateInput(attrs={"type": "date"})}

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        if user and user.role == User.Role.EXECUTIVE:
            self.fields["customer"].queryset = Customer.objects.filter(owner=user)

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("stage") == Opportunity.Stage.LOST and not cleaned.get("lost_reason", "").strip():
            self.add_error("lost_reason", "A reason is required for lost opportunities.")
        return cleaned
