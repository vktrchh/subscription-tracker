from core.infrastructure.clock import SystemClock
from core.infrastructure.unit_of_work import DjangoUnitOfWork

from subscriptions.application.services import (
    CategoryService,
    SubscriptionService,
)
from subscriptions.infrastructure.audit_logger import DjangoAuditLogger
from subscriptions.infrastructure.repositories import (
    DjangoAuditLogRepository,
    DjangoCategoryRepository,
    DjangoSubscriptionRepository,
)


def get_subscription_service() -> SubscriptionService:
    return SubscriptionService(
        subscriptions=DjangoSubscriptionRepository(),
        unit_of_work=DjangoUnitOfWork(),
        clock=SystemClock(),
        audit_logger=DjangoAuditLogger(
            repository=DjangoAuditLogRepository(),
        ),
    )
def get_category_service() -> CategoryService:
    return CategoryService(
        categories=DjangoCategoryRepository(),
        unit_of_work=DjangoUnitOfWork(),
    )


__all__ = [
    "SubscriptionService",
    "get_subscription_service",
    "CategoryService",
    "get_category_service",
]