import calendar
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Iterator

from .periodicity import Periodicity
from .snapshot import SubscriptionSnapshot


def add_months(d: date, months: int) -> date:
    """F_Sub_16: 31 янв + 1 мес → 28/29 фев."""
    month = d.month - 1 + months
    year = d.year + month // 12
    month = month % 12 + 1
    day = min(d.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def add_period(d: date, periodicity: Periodicity, interval_days: int | None) -> date:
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
    raise ValueError(periodicity)


@dataclass(frozen=True)
class ChargeSchedule:
    @staticmethod
    def next_charge_date(s: SubscriptionSnapshot, after: date) -> date:
        """F_Sub_16: первая дата >= after."""
        if s.next_charge_date and s.next_charge_date >= after:
            return s.next_charge_date
        current = s.next_charge_date or after
        while current < after:
            current = add_period(current, s.periodicity, s.interval_days)
        return current

    @staticmethod
    def charges_between(s: SubscriptionSnapshot, start: date, end: date) -> list[date]:
        """F_Calc_10: все даты списаний в [start, end], уважая cancel_date."""
        result: list[date] = []
        current = ChargeSchedule.next_charge_date(s, start)
        while current <= end:
            if s.cancel_date and current > s.cancel_date:
                break
            result.append(current)
            current = add_period(current, s.periodicity, s.interval_days)
        return result