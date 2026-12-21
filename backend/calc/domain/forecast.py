import calendar as _calendar
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal,  ROUND_HALF_UP

from .charge_schedule import ChargeSchedule
from .cost_calculator import CostCalculator
from .money import Money
from .snapshot import SubscriptionSnapshot


@dataclass(frozen=True)
class MonthForecast:
    month: str          # "2026-03"
    total: Decimal      # сумма списаний за месяц (в базовой валюте)
    count: int          # количество списаний
    currency: str       # базовая валюта


@dataclass(frozen=True)
class CalendarEvent:
    date: date
    subscription_id: int
    name: str
    amount: Decimal     # в валюте подписки, 2 знака
    currency: str       # валюта подписки


def _month_bounds(year: int, month: int) -> tuple[date, date]:
    first = date(year, month, 1)
    last = date(year, month, _calendar.monthrange(year, month)[1])
    return first, last


@dataclass(frozen=True)
class ForecastBuilder:
    """F_Calc_8, F_Calc_9, F_Calc_10, F_Calc_11."""

    # ---------- F_Calc_8, F_Calc_9 ----------
    @staticmethod
    def build(
        subs: list[SubscriptionSnapshot],
        months: int,
        rates: dict[str, Decimal],       # currency -> rate (к базовой)
        base_currency: str,
        today: date,
    ) -> list[MonthForecast]:
        """Сумма и количество списаний по каждому месяцу горизонта."""
        if not 1 <= months <= 12:
            raise ValueError("Горизонт 1..12 месяцев")

        # предзаполняем все месяцы горизонта нулями, чтобы пустые месяцы тоже были
        buckets: dict[str, dict] = {}
        order: list[str] = []
        for offset in range(months):
            idx = (today.month - 1) + offset
            y = today.year + idx // 12
            m = idx % 12 + 1
            key = f"{y:04d}-{m:02d}"
            order.append(key)
            buckets[key] = {"total": Decimal("0"), "count": 0}

        for s in subs:
            for charge_date in ChargeSchedule.charges_between(
                s, today, _horizon_end(today, months),
            ):
                key = f"{charge_date.year:04d}-{charge_date.month:02d}"
                if key not in buckets:
                    continue

                # эффективная стоимость (учитывает trial_end)
                money = CostCalculator.effective_cost(s, charge_date)

                # конвертация в базовую валюту, если нужно
                if money.currency != base_currency:
                    rate = rates.get(money.currency)
                    if rate is None:
                        raise KeyError(
                            f"Нет курса {money.currency}->{base_currency}"
                        )
                    money = money.to_base(rate, base_currency)

                buckets[key]["total"] += money.amount
                buckets[key]["count"] += 1

        return [
            MonthForecast(
                month=key,
                total=buckets[key]["total"].quantize(
                    Decimal("0.01"),
                    rounding=ROUND_HALF_UP,
                ),
                count=buckets[key]["count"],
                currency=base_currency,
            )
            for key in order
        ]

    # ---------- F_Calc_11 ----------
    @staticmethod
    def calendar(
        subs: list[SubscriptionSnapshot],
        days: int,
        today: date,
    ) -> list[CalendarEvent]:
        """Календарь на ближайшие `days` дней. Сумма — в валюте подписки."""
        if days <= 0:
            return []
        end = today + timedelta(days=days - 1)  # «ближайшие 30 дней» = [today, today+29]

        events: list[CalendarEvent] = []
        for s in subs:
            for charge_date in ChargeSchedule.charges_between(s, today, end):
                money = CostCalculator.effective_cost(s, charge_date)
                events.append(CalendarEvent(
                    date=charge_date,
                    subscription_id=s.id,
                    name=s.name,
                    amount=money.round_for_user(),
                    currency=money.currency,   # валюта подписки, не базовая
                ))

        events.sort(key=lambda e: (e.date, e.subscription_id))
        return events


def _horizon_end(today: date, months: int) -> date:
    """Последний день последнего месяца горизонта."""
    idx = (today.month - 1) + (months - 1)
    y = today.year + idx // 12
    m = idx % 12 + 1
    _, last = _month_bounds(y, m)
    return last