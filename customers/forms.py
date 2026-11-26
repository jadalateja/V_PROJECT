from django import forms
from crm_project.forms import BootstrapFormMixin
from .models import Contact, Customer, Note


class CustomerForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Customer
        fields = ("company_name", "industry", "phone", "city")


class ContactForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Contact
        fields = ("name", "designation", "email", "phone")


class NoteForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Note
        fields = ("text",)
