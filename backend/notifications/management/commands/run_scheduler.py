import logging

from zoneinfo import ZoneInfo

from core.infrastructure.clock import SystemClock
from subscriptions.services import process_due_charges
from sharing.services import SharingService

from apscheduler.schedulers.blocking import BlockingScheduler
from django.core.management.base import BaseCommand
from django.utils import timezone
from django_apscheduler.jobstores import DjangoJobStore

from notifications.services import NotificationService, send_due_reminders


logger = logging.getLogger(__name__)

def process_charges_job():
    today = SystemClock.now().astimezone(
        ZoneInfo("Europe/Moscow")
    ).date()

    return process_due_charges(
        today=today,
        share_for_user=SharingService.get_user_share,
    )


class Command(BaseCommand):
    help = "Start the APScheduler process."

    def handle(self, *args, **options):
        scheduler = BlockingScheduler(
            timezone="Europe/Moscow",
        )

        scheduler.add_jobstore(DjangoJobStore(), "default")

        scheduler.add_job(
            NotificationService.deliver_due,
            trigger="interval",
            seconds=60,
            id="resend_undelivered_notifications",
            replace_existing=True,
            max_instances=1,
            coalesce=True,
            next_run_time=timezone.now(),
        )

        scheduler.add_job(
            send_due_reminders,
            trigger="interval",
            minutes=5,
            id="send_due_reminders",
            replace_existing=True,
            max_instances=1,
            coalesce=True,
            next_run_time=timezone.now(),
        )

        scheduler.add_job(
            process_charges_job,
            trigger="interval",
            minutes=5,
            id="process_due_charges",
            replace_existing=True,
            max_instances=1,
            coalesce=True,
            next_run_time=timezone.now(),
        )

        self.stdout.write(
            self.style.SUCCESS("APScheduler started.")
        )

        try:
            scheduler.start()
        except (KeyboardInterrupt, SystemExit):
            scheduler.shutdown(wait=False)