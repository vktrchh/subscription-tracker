from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from .money import Money
from .periodicity import monthly_factor
from .snapshot import SubscriptionSnapshot


@dataclass(frozen=True)
class CostCalculator:
    """F_Calc_1, F_Calc_2, F_Calc_3, F_Calc_5"""

    @staticmethod
    def monthly_equivalent(s: SubscriptionSnapshot, on: date) -> Money:
        cost = CostCalculator.effective_cost(s, on)
        factor = monthly_factor(s.periodicity, s.interval_days)
        return cost.multiply(factor)

    @staticmethod
    def effective_cost(s: SubscriptionSnapshot, on: date) -> Money:
        """F_Calc_5: до trial_end включительно — trial-цена, после — cost_after_trial."""
        if s.trial_end and on <= s.trial_end:
            return s.cost
        if s.cost_after_trial is not None:
            return s.cost_after_trial
        return s.cost

    @staticmethod
    def to_base_monthly(s: SubscriptionSnapshot, on: date, rate: Decimal, base_currency: str) -> Money:
        """F_Calc_6: конвертация в базовую валюту. rate передаётся параметром."""
        monthly = CostCalculator.monthly_equivalent(s, on)
        if monthly.currency == base_currency:
            return monthly
        return monthly.to_base(rate, base_currency)