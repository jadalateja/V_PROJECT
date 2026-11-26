from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        MANAGER = "MANAGER", "Sales Manager"
        EXECUTIVE = "EXECUTIVE", "Sales Executive"
        SUPPORT = "SUPPORT", "Support Agent"

    role = models.CharField(max_length=12, choices=Role.choices, default=Role.EXECUTIVE)

    @property
    def is_admin_role(self):
        return self.role == self.Role.ADMIN
