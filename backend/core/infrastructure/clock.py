
from datetime import datetime, timezone


class SystemClock:
    """
    Реализация Clock для получения системного времени в UTC.
    """

    def now(self) -> datetime:
        return datetime.now(timezone.utc)
