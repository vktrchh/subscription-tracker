from zoneinfo import ZoneInfo

from django.utils import timezone


class SystemClock:
    @staticmethod
    def now():
        return timezone.now()

    @staticmethod
    def today():
        return timezone.localdate(
            timezone=ZoneInfo("Europe/Moscow")
        )