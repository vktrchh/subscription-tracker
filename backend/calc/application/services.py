from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from zoneinfo import ZoneInfo

from calc.domain.charge_schedule import ChargeSchedule
from calc.domain.cost_calculator import CostCalculator
from calc.domain.forecast import CalendarEvent, ForecastBuilder, MonthForecast
from calc.domain.money import Money
from calc.domain.periodicity import Periodicity
from calc.domain.snapshot import SubscriptionSnapshot


@dataclass
class CalculationService:
    subscriptions: "SubscriptionReader"
    rates: "RateProvider"
    clock: "Clock"                       # объект с методом now() -> date

    # ---------- F_Calc_3, F_Calc_7, F_Calc_13 ----------
    def monthly_summary(
            self,
            owner_id: int,
            base_currency: str,
            limit: Decimal | None,
    ) -> dict:
        today = self.clock.now().astimezone(
            ZoneInfo("Europe/Moscow")
        ).date()
        subs = self._snapshots(owner_id)

        total = Decimal("0")
        stale = False
        exchange_rates = {}

        for subscription in subs:
            if subscription.status != "активна":
                continue

            if subscription.cost.currency == base_currency:
                rate = Decimal("1")
            else:
                pair = (
                    subscription.cost.currency,
                    base_currency,
                )

                if pair not in exchange_rates:
                    quote = self.rates.get(
                        subscription.cost.currency,
                        base_currency,
                        today,
                    )

                    stale = stale or quote.stale

                    exchange_rates[pair] = {
                        "base_currency": subscription.cost.currency,
                        "quote_currency": base_currency,
                        "rate": str(quote.rate),
                        "date": quote.date.isoformat(),
                        "stale": quote.stale,
                    }

                rate = Decimal(exchange_rates[pair]["rate"])
            total += CostCalculator.to_base_monthly(
                subscription,
                today,
                rate,
                base_currency,
            ).amount

        year_total = (total * Decimal("12")).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )

        total = total.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )

        if limit is not None:
            limit = limit.quantize(
                Decimal("0.01"),
                rounding=ROUND_HALF_UP,
            )

        over = (total - limit) if limit is not None else Decimal("0")
        over = max(over, Decimal("0")).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )

        return {
            "total": str(total),
            "year_total": str(year_total),
            "currency": base_currency,
            "limit": str(limit) if limit is not None else None,
            "over_limit": str(over),
            "stale_rate": stale,
            "stale_rate_date": min(
                (
                    item["date"]
                    for item in exchange_rates.values()
                    if item["stale"]
                ),
                default=None,
            ),
            "exchange_rates": list(exchange_rates.values()),
        }

    # ---------- F_Calc_8..10 ----------
    def forecast(self, owner_id: int, base_currency: str,
                 months: int) -> list[MonthForecast]:
        today = self.clock.now().astimezone(
            ZoneInfo("Europe/Moscow")
        ).date()
        subs = self._snapshots(owner_id)
        rates = self._rates_map(subs, base_currency, today)
        return ForecastBuilder.build(subs, months, rates, base_currency, today)

    # ---------- F_Calc_11 ----------
    def calendar(self, owner_id: int, days: int = 30) -> list[CalendarEvent]:
        today = self.clock.now().astimezone(
            ZoneInfo("Europe/Moscow")
        ).date()
        subs = self._snapshots(owner_id)
        return ForecastBuilder.calendar(subs, days, today)

    # ---------- F_Calc_12 ----------
    def check_limit(self, owner_id: int, base_currency: str,
                    limit: Decimal | None) -> bool:
        return Decimal(
            self.monthly_summary(owner_id, base_currency, limit)["over_limit"]
        ) > 0

    # ---------- internal ----------
    def _snapshots(self, owner_id: int) -> list[SubscriptionSnapshot]:
        rows = self.subscriptions.list_for_calc(owner_id)

        return [
            self._to_snapshot(r, owner_id)
            for r in rows
        ]

    def _to_snapshot(self, r, owner_id: int) -> SubscriptionSnapshot:
        personal_cost = self.subscriptions.cost_for_user(
            r,
            owner_id,
            r.cost,
        )

        personal_cost_after_trial = (
            self.subscriptions.cost_for_user(
                r,
                owner_id,
                r.cost_after_trial,
            )
            if r.cost_after_trial is not None
            else None
        )

        return SubscriptionSnapshot(
            id=r.id,
            name=r.name,
            cost=Money(personal_cost, r.currency),
            periodicity=_PERIODICITY_MAP[r.periodicity],
            interval_days=r.custom_interval_days,
            trial_end=r.trial_ends_on,
            cost_after_trial=(
                Money(personal_cost_after_trial, r.currency)
                if personal_cost_after_trial is not None
                else None
            ),
            cancel_date=r.cancelled_on,
            next_charge_date=r.next_charge_date,
            status=r.status,
        )

    def _rates_map(
            self,
            subs,
            base_currency,
            today,
    ) -> dict[str, Decimal]:

        result = {
            base_currency: Decimal("1"),
        }

        for subscription in subs:
            if ChargeSchedule.next_charge_date(subscription, today) is None:
                continue

            if subscription.cost.currency not in result:
                quote = self.rates.get(
                    subscription.cost.currency,
                    base_currency,
                    today,
                )

                result[subscription.cost.currency] = quote.rate

        return result


_PERIODICITY_MAP = {
    "неделя": Periodicity.WEEK,
    "месяц": Periodicity.MONTH,
    "квартал": Periodicity.QUARTER,
    "год": Periodicity.YEAR,
    "произвольный интервал": Periodicity.CUSTOM,
}