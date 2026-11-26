from django import forms
from accounts.models import User
from crm_project.forms import BootstrapFormMixin
from .models import Ticket


class TicketForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ("customer", "title", "description", "priority", "status", "assigned_to")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["assigned_to"].queryset = User.objects.filter(role=User.Role.SUPPORT, is_active=True)
