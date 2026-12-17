import logging

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from django.conf import settings
from django.core.management.base import BaseCommand
from django_apscheduler.jobstores import DjangoJobStore

from notifications.services import resend_undelivered_notifications, send_due_reminders
from subscriptions.services import process_due_charges

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Start APScheduler process (APScheduler 3.10)."

    def handle(self, *args, **options):
        scheduler = BlockingScheduler(timezone=settings.TIME_ZONE)
        scheduler.add_jobstore(DjangoJobStore(), "default")

        # Job 1: обработка списаний
        scheduler.add_job(
            process_due_charges,
            trigger=CronTrigger(minute="*/5"),
            id="process_due_charges",
            replace_existing=True,
            max_instances=1,
            misfire_grace_time=60,
        )

        # Job 2: напоминания
        scheduler.add_job(
            send_due_reminders,
            trigger=CronTrigger(hour="9", minute="0"),
            id="send_due_reminders",
            replace_existing=True,
            max_instances=1,
            misfire_grace_time=300,
        )

        # Job 3: повторная отправка
        scheduler.add_job(
            resend_undelivered_notifications,
            trigger=CronTrigger(minute="*/10"),
            id="resend_undelivered_notifications",
            replace_existing=True,
            max_instances=1,
            misfire_grace_time=120,
        )

        self.stdout.write(self.style.SUCCESS("APScheduler started with DB jobstore."))
        try:
            scheduler.start()
        except (KeyboardInterrupt, SystemExit):
            scheduler.shutdown(wait=False)