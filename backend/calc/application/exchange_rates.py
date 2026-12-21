import logging

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from calc.application.ports import ExchangeRateRepository
from core.application.ports import (
    Clock,
    ExchangeRateGateway,
    ExchangeRateGatewayError,
)


logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ExchangeRateQuote:
    rate: Decimal
    date: date
    stale: bool

    def __iter__(self):
        # Совместимость с существующим CalculationService.
        yield self.rate
        yield not self.stale


class ExchangeRateUnavailable(Exception):
    """Нет доступного курса валюты."""


class CachedExchangeRateProvider:

    def __init__(
        self,
        gateway: ExchangeRateGateway,
        repository: ExchangeRateRepository,
        clock: Clock,
    ) -> None:
        self.gateway = gateway
        self.repository = repository
        self.clock = clock

    def get(
        self,
        base_currency: str,
        quote_currency: str,
        on_date: date,
    ) -> ExchangeRateQuote:

        base_currency = base_currency.strip().upper()
        quote_currency = quote_currency.strip().upper()

        currency_pair = f"{base_currency}/{quote_currency}"

        if base_currency == quote_currency:
            logger.info(
                "Exchange rate resolved",
                extra={
                    "currency_pair": currency_pair,
                    "result": "identity_rate",
                },
            )

            return ExchangeRateQuote(
                rate=Decimal("1"),
                date=on_date,
                stale=False,
            )

        cached = self.repository.get_for_date(
            base_currency,
            quote_currency,
            on_date,
        )

        if cached is not None:
            logger.info(
                "Exchange rate resolved",
                extra={
                    "currency_pair": currency_pair,
                    "result": "cache_hit",
                },
            )

            return ExchangeRateQuote(
                rate=cached.rate,
                date=cached.date,
                stale=False,
            )

        try:
            rates = self.gateway.fetch_latest(base_currency)

        except ExchangeRateGatewayError as exc:
            return self._fallback(
                base_currency,
                quote_currency,
                on_date,
                currency_pair,
                exc,
            )

        requested_rate = rates.get(quote_currency)

        if requested_rate is None:
            return self._fallback(
                base_currency,
                quote_currency,
                on_date,
                currency_pair,
                ExchangeRateUnavailable(
                    "Requested currency pair was not returned."
                ),
            )

        rate_date, rate = requested_rate

        if rate_date > on_date:
            return self._fallback(
                base_currency,
                quote_currency,
                on_date,
                currency_pair,
                ExchangeRateUnavailable(
                    "Exchange rate date is in the future."
                ),
            )

        fetched_at = self.clock.now()

        self.repository.save_rates(
            base_currency,
            rates,
            fetched_at,
        )

        logger.info(
            "Exchange rate retrieved",
            extra={
                "currency_pair": currency_pair,
                "result": "fresh",
            },
        )

        return ExchangeRateQuote(
            rate=rate,
            date=rate_date,
            stale=rate_date < on_date,
        )

    def _fallback(
        self,
        base_currency: str,
        quote_currency: str,
        on_date: date,
        currency_pair: str,
        error: Exception,
    ) -> ExchangeRateQuote:

        cached = self.repository.get_latest(
            base_currency,
            quote_currency,
            on_date,
        )

        if cached is None:
            logger.error(
                "Exchange rate unavailable",
                extra={
                    "currency_pair": currency_pair,
                    "result": "unavailable",
                    "error": str(error),
                },
            )

            raise ExchangeRateUnavailable(
                f"No saved exchange rate for {currency_pair}."
            ) from error

        logger.warning(
            "Using stale exchange rate",
            extra={
                "currency_pair": currency_pair,
                "result": "stale_fallback",
                "error": str(error),
            },
        )

        return ExchangeRateQuote(
            rate=cached.rate,
            date=cached.date,
            stale=True,
        )