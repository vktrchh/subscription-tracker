from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from .cost_calculator import CostCalculator
from .charge_schedule import ChargeSchedule
from .money import Money
from .snapshot import SubscriptionSnapshot


@dataclass(frozen=True)
class MonthForecast:
    month: str            # "2026-03"
    total: Decimal
    currency: str


@dataclass(frozen=True)
class ForecastBuilder:
    @staticmethod
    def build(
        subs: list[SubscriptionSnapshot],
        months: int,
        rates: dict[str, Decimal],       # currency -> rate
        base_currency: str,
        today: date,
    ) -> list[MonthForecast]:
        """F_Calc_8, F_Calc_9, F_Calc_10"""
        if not 1 <= months <= 12:
            raise ValueError("Горизонт 1..12 месяцев")

        result: dict[str, Decimal] = {}
        for offset in range(months):
            m = (today.year + (today.month - 1 + offset) // 12,
                 (today.month - 1 + offset) % 12 + 1)
            first = date(m[0], m[1], 1)
            last = date(m[0], m[1],
                        __import__("calendar").monthrange(*m)[1])

            total = Decimal("0")
            for s in subs:
                for charge_date in ChargeSchedule.charges_between(s, first, last):
                    money = CostCalculator.effective_cost(s, charge_date)
                    if money.currency != base_currency:
                        money = money.to_base(rates[money.currency], base_currency)
                    total += money.amount
            result[f"{m[0]:04d}-{m[1]:02d}"] = total.quantize(Decimal("0.01"))

        return [MonthForecast(month=k, total=v, currency=base_currency)
                for k, v in result.items()]

    @staticmethod
    def calendar(
        subs: list[SubscriptionSnapshot],
        days: int,
        base_currency: str,
        rates: dict[str, Decimal],
        today: date,
    ) -> list[dict]:
        """F_Calc_11: календарь на N дней вперёд."""
        end = today + __import__("datetime").timedelta(days=days)
        events: list[dict] = []
        for s in subs:
            for d in ChargeSchedule.charges_between(s, today, end):
                money = CostCalculator.effective_cost(s, d)
                if money.currency != base_currency:
                    money = money.to_base(rates[money.currency], base_currency)
                events.append({"date": d.isoformat(),
                               "subscription_id": s.id,
                               "amount": str(money.round_for_user()),
                               "currency": base_currency})
        return sorted(events, key=lambda e: e["date"])