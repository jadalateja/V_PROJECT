from datetime import timedelta
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from .models import Activity

User = get_user_model()


class ActivityTests(TestCase):
    def test_pending_past_due_activity_is_overdue(self):
        user = User.objects.create_user(username="seller", password="StrongPass123!", role=User.Role.EXECUTIVE)
        task = Activity.objects.create(user=user, subject="Call back", due_date=timezone.now() - timedelta(hours=1))
        self.assertTrue(task.is_overdue)
