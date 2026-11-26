from django import forms
from django.contrib.auth.forms import UserCreationForm
from crm_project.forms import BootstrapFormMixin
from .models import User


class UserCreateForm(BootstrapFormMixin, UserCreationForm):
    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email", "role")


class UserRoleForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email", "role", "is_active")
