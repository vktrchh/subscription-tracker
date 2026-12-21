from core.infrastructure.clock import SystemClock
from core.infrastructure.unit_of_work import DjangoUnitOfWork
from subscriptions.models import Subscription, ChargeEvent
from django.db.models import Q

from datetime import timedelta
from django.db import transaction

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


def get_reminder_candidates(target, *, trial=False):
    date_field = "trial_ends_on" if trial else "next_charge_date"

    return list(
        Subscription.objects.filter(
            status=Subscription.Status.ACTIVE,
            **{date_field: target},
        )
        .filter(
            Q(cancelled_on__isnull=True)
            | Q(cancelled_on__gt=target)
        )
        .select_related("owner")
    )


def process_due_charges():
    """
    Job 1: обработка наступившего списания.
    """
    now = SystemClock.now()
    due = Subscription.objects.filter(
        next_charge_date__lte=now,
        is_active=True,
    ).select_for_update(skip_locked=True)

    with transaction.atomic():
        for sub in due:
            period_key = f"{sub.id}:{sub.next_charge_date.date().isoformat()}"
            # unique constraint на (subscription_id, period_key) защищает от дубля
            event, created = ChargeEvent.objects.get_or_create(
                subscription=sub,
                period_key=period_key,
                defaults={"amount": sub.amount, "status": "pending"},
            )
            if created:
                sub.next_charge_date = sub.next_charge_date + timedelta(days=sub.period_days)
                sub.save(update_fields=["next_charge_date"])
    return due.count()


__all__ = [
    "get_reminder_candidates",
    "SubscriptionService",
    "get_subscription_service",
    "CategoryService",
    "get_category_service",
]
