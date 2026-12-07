from enum import Enum
from decimal import Decimal


class Periodicity(str, Enum):
    WEEK = "week"
    MONTH = "month"
    QUARTER = "quarter"
    YEAR = "year"
    CUSTOM = "custom"


def monthly_factor(periodicity: Periodicity, interval_days: int | None = None) -> Decimal:
    """F_Calc_1: коэффициент пересчёта к месяцу."""
    if periodicity == Periodicity.WEEK:
        return Decimal(52) / Decimal(12)
    if periodicity == Periodicity.MONTH:
        return Decimal(1)
    if periodicity == Periodicity.QUARTER:
        return Decimal(1) / Decimal(3)
    if periodicity == Periodicity.YEAR:
        return Decimal(1) / Decimal(12)
    if periodicity == Periodicity.CUSTOM:
        if not interval_days:
            raise ValueError("Для произвольного интервала нужен interval_days")
        return Decimal(365) / (Decimal(12) * Decimal(interval_days))
    raise ValueError(f"Неизвестная периодичность: {periodicity}")