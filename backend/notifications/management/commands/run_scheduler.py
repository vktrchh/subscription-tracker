import logging

from apscheduler.schedulers.blocking import BlockingScheduler
from django.conf import settings
from django.core.management.base import BaseCommand
from pytz import timezone

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Start the APScheduler process."

    def handle(self, *args, **options):
        scheduler = BlockingScheduler(
            timezone=timezone(settings.TIME_ZONE),
        )
        scheduler.add_job(
            self._heartbeat,
            trigger="interval",
            minutes=5,
            id="scheduler-heartbeat",
            replace_existing=True,
            max_instances=1,
        )

        self.stdout.write(
            self.style.SUCCESS(
                "APScheduler started. No application jobs are registered yet."
            )
        )

        try:
            scheduler.start()
        except (KeyboardInterrupt, SystemExit):
            self.stdout.write("APScheduler stopped.")
            scheduler.shutdown(wait=False)

    @staticmethod
    def _heartbeat():
        logger.info(
            "Scheduler is alive. Application notification jobs are not implemented yet."
        )
