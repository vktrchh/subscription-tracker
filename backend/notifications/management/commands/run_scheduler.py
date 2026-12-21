import logging

from apscheduler.schedulers.blocking import BlockingScheduler
from django.core.management.base import BaseCommand
from django.utils import timezone
from django_apscheduler.jobstores import DjangoJobStore

from notifications.services import NotificationService


logger = logging.getLogger(__name__)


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

        self.stdout.write(
            self.style.SUCCESS("APScheduler started.")
        )

        try:
            scheduler.start()
        except (KeyboardInterrupt, SystemExit):
            scheduler.shutdown(wait=False)