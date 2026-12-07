from datetime import date, datetime
from decimal import Decimal

from django.db import transaction

from calc.application.ports import StoredExchangeRate
from calc.models import ExchangeRate


class DjangoExchangeRateRepository:

    def get_for_date(
        self,
        base_currency: str,
        quote_currency: str,
        rate_date: date,
    ) -> StoredExchangeRate | None:
        instance = ExchangeRate.objects.filter(
            base_currency=base_currency,
            quote_currency=quote_currency,
            date=rate_date,
        ).first()

        if instance is None:
            return None

        return StoredExchangeRate(
            rate=instance.rate,
            date=instance.date,
            fetched_at=instance.fetched_at,
        )

    def get_latest(
        self,
        base_currency: str,
        quote_currency: str,
        on_or_before: date,
    ) -> StoredExchangeRate | None:
        instance = (
            ExchangeRate.objects
            .filter(
                base_currency=base_currency,
                quote_currency=quote_currency,
                date__lte=on_or_before,
            )
            .order_by("-date")
            .first()
        )

        if instance is None:
            return None

        return StoredExchangeRate(
            rate=instance.rate,
            date=instance.date,
            fetched_at=instance.fetched_at,
        )

    def save_rates(
        self,
        base_currency: str,
        rates: dict[str, tuple[date, Decimal]],
        fetched_at: datetime,
    ) -> None:
        with transaction.atomic():
            for quote_currency, (rate_date, rate) in rates.items():
                ExchangeRate.objects.update_or_create(
                    base_currency=base_currency,
                    quote_currency=quote_currency,
                    date=rate_date,
                    defaults={
                        "rate": rate,
                        "fetched_at": fetched_at,
                    },
                )