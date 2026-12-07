
import json

from datetime import date
from decimal import Decimal, InvalidOperation

import requests

from core.application.ports import (
    ExchangeRateGateway,
    ExchangeRateGatewayError,
)

from core.domain.currencies import SUPPORTED_CURRENCIES

class ExchangeRateAPIError(ExchangeRateGatewayError):
    """Ошибка получения валютных курсов."""


class ExchangeRateAPIClient(ExchangeRateGateway):
    BASE_URL = "https://api.frankfurter.dev/v2/rates"
    DEFAULT_TIMEOUT = 5.0

    def __init__(
        self,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        if timeout <= 0:
            raise ValueError("Timeout must be positive.")

        self.timeout = timeout

    def fetch_latest(
        self,
        base_currency: str,
    ) -> dict[str, tuple[date, Decimal]]:

        base_currency = base_currency.strip().upper()

        if base_currency not in SUPPORTED_CURRENCIES:
            raise ValueError("Unsupported currency.")

        try:
            response = requests.get(
                self.BASE_URL,
                params={
                    "base": base_currency,
                    "quotes": ",".join(
                        sorted(SUPPORTED_CURRENCIES - {base_currency})
                    ),
                },
                headers={"Accept": "application/json"},
                timeout=self.timeout,
            )

            response.raise_for_status()

        except requests.Timeout as exc:
            raise ExchangeRateAPIError(
                "Frankfurter request timed out."
            ) from exc

        except requests.HTTPError as exc:
            status_code = (
                exc.response.status_code
                if exc.response is not None
                else "unknown"
            )

            raise ExchangeRateAPIError(
                f"Frankfurter returned HTTP {status_code}."
            ) from exc

        except requests.RequestException as exc:
            raise ExchangeRateAPIError(
                "Unable to connect to Frankfurter."
            ) from exc

        try:
            data = json.loads(
                response.content.decode("utf-8"),
                parse_float=Decimal,
            )

        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ExchangeRateAPIError(
                "Invalid JSON response."
            ) from exc

        if not isinstance(data, list) or not data:
            raise ExchangeRateAPIError(
                "Currency rates are missing."
            )

        rates: dict[str, tuple[date, Decimal]] = {}


        for item in data:
            if not isinstance(item, dict):
                raise ExchangeRateAPIError(
                    "Invalid response structure."
                )

            if item.get("base") != base_currency:
                raise ExchangeRateAPIError(
                    "Unexpected base currency."
                )

            currency = item.get("quote")

            if not isinstance(currency, str) or currency not in SUPPORTED_CURRENCIES:
                raise ExchangeRateAPIError("Invalid currency code.")

            if currency in rates:
                raise ExchangeRateAPIError(
                    f"Duplicate currency: {currency}."
                )

            raw_date = item.get("date")

            try:
                rate_date = date.fromisoformat(raw_date)

            except (TypeError, ValueError) as exc:
                raise ExchangeRateAPIError(
                    "Invalid exchange rate date."
                ) from exc



            raw_rate = item.get("rate")

            if isinstance(raw_rate, bool):
                raise ExchangeRateAPIError(
                    f"Invalid rate for {currency}."
                )

            try:
                rate = Decimal(str(raw_rate))

            except (InvalidOperation, TypeError, ValueError) as exc:
                raise ExchangeRateAPIError(
                    f"Invalid rate for {currency}."
                ) from exc

            if not rate.is_finite() or rate <= 0:
                raise ExchangeRateAPIError(
                    f"Invalid rate for {currency}."
                )

            rates[currency] = (rate_date, rate)

        if not rates:
            raise ExchangeRateAPIError(
                "Currency rates are missing."
            )

        return rates
