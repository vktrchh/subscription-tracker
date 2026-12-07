from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from typing import Protocol


@dataclass(frozen=True)
class StoredExchangeRate:
    rate: Decimal
    date: date
    fetched_at: datetime


class ExchangeRateRepository(Protocol):

    def get_for_date(
        self,
        base_currency: str,
        quote_currency: str,
        rate_date: date,
    ) -> StoredExchangeRate | None:
        ...

    def get_latest(
        self,
        base_currency: str,
        quote_currency: str,
        on_or_before: date,
    ) -> StoredExchangeRate | None:
        ...

    def save_rates(
        self,
        base_currency: str,
        rates: dict[str, tuple[date, Decimal]],
        fetched_at: datetime,
    ) -> None:
        ...