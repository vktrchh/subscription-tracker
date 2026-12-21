import calendar
from dataclasses import dataclass
from datetime import date, timedelta

from .periodicity import Periodicity
from .snapshot import SubscriptionSnapshot


def add_months(d: date, months: int) -> date:
    """F_Sub_16: при сдвиге на месяцы — последний день целевого месяца,
    если исходного числа в нём нет (31 янв + 1 мес → 28/29 фев)."""
    month_index = d.month - 1 + months
    year = d.year + month_index // 12
    month = month_index % 12 + 1
    day = min(d.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def add_period(d: date, periodicity: Periodicity, interval_days: int | None) -> date:
    """Следующая дата списания после d (не включая d)."""
    if periodicity == Periodicity.WEEK:
        return d + timedelta(days=7)
    if periodicity == Periodicity.MONTH:
        return add_months(d, 1)
    if periodicity == Periodicity.QUARTER:
        return add_months(d, 3)
    if periodicity == Periodicity.YEAR:
        return add_months(d, 12)
    if periodicity == Periodicity.CUSTOM:
        if not interval_days:
            raise ValueError("CUSTOM требует interval_days")
        return d + timedelta(days=interval_days)
    raise ValueError(f"Неизвестная периодичность: {periodicity}")


@dataclass(frozen=True)
class ChargeSchedule:
    """F_Sub_16, F_Calc_10."""

    @staticmethod
    def next_charge_date(s: SubscriptionSnapshot, after: date) -> date | None:
        if s.status == "приостановлена":
            return None

        if s.status == "отменена" and s.cancel_date is None:
            return None

        if s.next_charge_date is None:
            return None

        if s.cancel_date is not None and after > s.cancel_date:
            return None

        current = s.next_charge_date

        while current < after:
            current = add_period(
                current,
                s.periodicity,
                s.interval_days,
            )

        if s.cancel_date is not None and current > s.cancel_date:
            return None

        return current

    @staticmethod
    def charges_between(s: SubscriptionSnapshot, start: date, end: date) -> list[date]:
        """Все даты списаний в [start, end], уважая cancel_date."""
        if end < start:
            return []

        result: list[date] = []
        current = ChargeSchedule.next_charge_date(s, start)
        while current is not None and current <= end:
            result.append(current)
            current = add_period(current, s.periodicity, s.interval_days)
            if s.cancel_date is not None and current > s.cancel_date:
                break
        return result