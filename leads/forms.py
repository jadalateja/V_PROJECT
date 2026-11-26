from django import forms
from accounts.models import User
from crm_project.forms import BootstrapFormMixin
from .models import Lead


class LeadAssignmentForm(forms.Form):
    assigned_to = forms.ModelChoiceField(
        queryset=User.objects.none(), required=False, empty_label="Unassigned",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["assigned_to"].queryset = User.objects.filter(role=User.Role.EXECUTIVE, is_active=True)


class LeadForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Lead
        fields = ("name", "email", "source", "status", "assigned_to")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["assigned_to"].queryset = User.objects.filter(role=User.Role.EXECUTIVE, is_active=True)
