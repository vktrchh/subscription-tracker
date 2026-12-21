from dataclasses import dataclass
from datetime import date
from typing import Optional

from .money import Money
from .periodicity import Periodicity


@dataclass(frozen=True)
class SubscriptionSnapshot:
    id: int
    name: str
    cost: Money
    periodicity: Periodicity
    interval_days: Optional[int] = None
    trial_end: Optional[date] = None
    cost_after_trial: Optional[Money] = None
    cancel_date: Optional[date] = None
    next_charge_date: Optional[date] = None
    status: str = "активна"