from django import forms
from accounts.models import User
from crm_project.forms import BootstrapFormMixin
from customers.models import Customer
from leads.models import Lead
from .models import Activity


class ActivityForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Activity
        fields = ("type", "subject", "due_date", "status", "customer", "lead")
        widgets = {"due_date": forms.DateTimeInput(attrs={"type": "datetime-local"})}

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        if user and user.role == User.Role.EXECUTIVE:
            self.fields["customer"].queryset = Customer.objects.filter(owner=user)
            self.fields["lead"].queryset = Lead.objects.filter(assigned_to=user)
        elif user and user.role == User.Role.SUPPORT:
            self.fields["customer"].queryset = Customer.objects.filter(tickets__assigned_to=user).distinct()
            self.fields["lead"].queryset = Lead.objects.none()
