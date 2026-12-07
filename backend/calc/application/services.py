from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from typing import Callable

from calc.domain.cost_calculator import CostCalculator
from calc.domain.forecast import ForecastBuilder
from calc.domain.periodicity import Periodicity
from calc.domain.snapshot import SubscriptionSnapshot
from calc.domain.money import Money


@dataclass
class CalculationService:
    subscriptions: "SubscriptionReader"
    rates: "RateProvider"
    clock: Callable[[], date]

    # --- F_Calc_3, F_Calc_7, F_Calc_13 ---
    def monthly_summary(self, owner_id: int, base_currency: str, limit: Decimal | None):
        today = self.clock()
        subs = self._snapshots(owner_id)
        total = Decimal("0")
        stale_rate = False
        for s in subs:
            rate = Decimal("1")
            if s.cost.currency != base_currency:
                rate, fresh = self.rates.get(s.cost.currency, base_currency, today)
                stale_rate = stale_rate or not fresh
            monthly = CostCalculator.to_base_monthly(s, today, rate, base_currency)
            total += monthly.amount
        total = total.quantize(Decimal("0.01"))
        over = max(total - limit, Decimal("0")) if limit is not None else Decimal("0")
        return {
            "total": str(total),
            "currency": base_currency,
            "limit": str(limit) if limit is not None else None,
            "over_limit": str(over.quantize(Decimal("0.01"))),
            "stale_rate": stale_rate,
        }

    # --- F_Calc_8..10 ---
    def forecast(self, owner_id: int, base_currency: str, months: int):
        today = self.clock()
        subs = self._snapshots(owner_id)
        rates = self._rates_map(subs, base_currency, today)
        return ForecastBuilder.build(subs, months, rates, base_currency, today)

    # --- F_Calc_11 ---
    def calendar(self, owner_id: int, base_currency: str, days: int = 30):
        today = self.clock()
        subs = self._snapshots(owner_id)
        rates = self._rates_map(subs, base_currency, today)
        return ForecastBuilder.calendar(subs, days, base_currency, rates, today)

    # --- F_Calc_12 ---
    def check_limit(self, owner_id: int, base_currency: str, limit: Decimal | None):
        s = self.monthly_summary(owner_id, base_currency, limit)
        return Decimal(s["over_limit"]) > 0

    # --- внутренние ---
    def _snapshots(self, owner_id: int) -> list[SubscriptionSnapshot]:
        rows = self.subscriptions.list_for_calc(owner_id)
        return [self._to_snapshot(r) for r in rows if r.status == "активна"]

    @staticmethod
    def _to_snapshot(r) -> SubscriptionSnapshot:
        return SubscriptionSnapshot(
            id=r.pk,
            cost=Money(r.cost, r.currency),
            periodicity=Periodicity(r.periodicity),
            interval_days=r.custom_interval_days,
            trial_end=r.trial_ends_on,
            cost_after_trial=(
                Money(r.cost_after_trial, r.currency)
                if r.cost_after_trial is not None else None
            ),
            cancel_date=r.cancelled_on,
            next_charge_date=r.next_charge_date,
        )

    def _rates_map(self, subs, base_currency, today) -> dict[str, Decimal]:
        result: dict[str, Decimal] = {base_currency: Decimal("1")}
        for s in subs:
            if s.cost.currency not in result:
                result[s.cost.currency], _ = self.rates.get(
                    s.cost.currency, base_currency, today
                )
        return result