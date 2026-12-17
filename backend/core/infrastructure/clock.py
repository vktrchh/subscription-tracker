from django.utils import timezone


class Clock:
    @staticmethod
    def now():
        return timezone.now()

    @staticmethod
    def today():
        return timezone.localdate()