from django.conf import settings
from django.core.mail import send_mail
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from activities.models import Activity


class Command(BaseCommand):
    help = "Email users a reminder for pending tasks due within the next day."

    def handle(self, *args, **options):
        now = timezone.now()
        tasks = Activity.objects.select_related("user").filter(
            type=Activity.Type.TASK, status=Activity.Status.PENDING,
            due_date__gte=now, due_date__lte=now + timedelta(days=1),
        )
        sent = 0
        for task in tasks:
            if task.user.email:
                send_mail("Task due soon: %s" % task.subject,
                          "Your task is due at %s." % task.due_date,
                          settings.DEFAULT_FROM_EMAIL, [task.user.email])
                sent += 1
        self.stdout.write(self.style.SUCCESS("Sent %s task reminder(s)." % sent))
