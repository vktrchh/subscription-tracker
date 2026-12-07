from django.conf import settings
from django.utils.module_loading import import_string

from calc.application.services import CalculationService
from calc.application.exchange_rates import CachedExchangeRateProvider
from calc.infrastructure.exchange_rate_repository import (
    DjangoExchangeRateRepository,
)

from core.infrastructure.clock import SystemClock
from subscriptions.services import get_subscription_service


class CalculationSubscriptionReader:

    def __init__(self):
        self.subscription_service = get_subscription_service()

    def list_for_calc(self, owner_id: int):
        return self.subscription_service.list(
            owner_id=owner_id,
        )


def get_exchange_rate_provider() -> CachedExchangeRateProvider:
    gateway_class = import_string(
        settings.EXCHANGE_RATE_GATEWAY,
    )

    return CachedExchangeRateProvider(
        gateway=gateway_class(),
        repository=DjangoExchangeRateRepository(),
        clock=SystemClock(),
    )


def get_calculation_service() -> CalculationService:
    return CalculationService(
        subscriptions=CalculationSubscriptionReader(),
        rates=get_exchange_rate_provider(),
        clock=SystemClock(),
    )