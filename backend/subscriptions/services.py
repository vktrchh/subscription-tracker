from core.infrastructure.clock import SystemClock
from core.infrastructure.unit_of_work import DjangoUnitOfWork
from subscriptions.models import (
    Subscription,
    SubscriptionMember,
    ChargeEvent,
)
from django.db.models import Q, Prefetch

from calc.domain.charge_schedule import add_period
from calc.domain.periodicity import Periodicity

from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo
import logging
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

logger = logging.getLogger(__name__)
MOSCOW_TZ = ZoneInfo("Europe/Moscow")

PERIODICITY_MAP = {
    "неделя": Periodicity.WEEK,
    "месяц": Periodicity.MONTH,
    "квартал": Periodicity.QUARTER,
    "год": Periodicity.YEAR,
    "произвольный интервал": Periodicity.CUSTOM,
}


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


def process_due_charges(*, today, share_for_user) -> int:
    due_ids = list(
        Subscription.objects.filter(
            status=Subscription.Status.ACTIVE,
            next_charge_date__lte=today,
        ).values_list("id", flat=True)
    )

    created_count = 0

    for subscription_id in due_ids:
        try:
            with transaction.atomic():
                sub = (
                    Subscription.objects
                    .select_for_update(
                        of=("self",),
                        skip_locked=True,
                    )
                    .filter(
                        id=subscription_id,
                        status=Subscription.Status.ACTIVE,
                    )
                    .select_related("category")
                    .prefetch_related(
                        Prefetch(
                            "members",
                            queryset=SubscriptionMember.objects.filter(
                                status=SubscriptionMember.Status.ACTIVE,
                            ).order_by("id"),
                            to_attr="calc_members",
                        )
                    )
                    .first()
                )

                if sub is None:
                    continue

                sub_created = 0
                charge_date = sub.next_charge_date

                while charge_date <= today:
                    if (
                            sub.cancelled_on is not None
                            and charge_date >= sub.cancelled_on
                    ):
                        break

                    next_date = add_period(
                        charge_date,
                        PERIODICITY_MAP[sub.periodicity],
                        sub.custom_interval_days,
                    )

                    if next_date <= charge_date:
                        raise ValueError(
                            "Некорректный период списания."
                        )

                    amount = sub.cost

                    if (
                            sub.cost_after_trial is not None
                            and (
                            sub.trial_ends_on is None
                            or charge_date > sub.trial_ends_on
                    )
                    ):
                        amount = sub.cost_after_trial

                    user_ids = {sub.owner_id}

                    if sub.is_shared:
                        user_ids.update(
                            member.user_id
                            for member in sub.calc_members
                        )

                    charged_at = datetime.combine(
                        charge_date,
                        time.min,
                        tzinfo=MOSCOW_TZ,
                    )

                    for user_id in user_ids:
                        personal_amount = share_for_user(
                            sub,
                            user_id,
                            amount,
                        )

                        _, created = ChargeEvent.objects.get_or_create(
                            subscription=sub,
                            user_id=user_id,
                            charged_at=charged_at,
                            defaults={
                                "amount": personal_amount,
                                "currency": sub.currency,
                                "category": sub.category,
                                "category_name_snapshot": (
                                    sub.category.name
                                    if sub.category else None
                                ),
                            },
                        )

                        sub_created += int(created)

                    charge_date = next_date

                sub.next_charge_date = charge_date
                sub.save(
                    update_fields=[
                        "next_charge_date",
                        "updated_at",
                    ]
                )

            created_count += sub_created

        except Exception:
            logger.exception(
                "Ошибка обработки списания подписки %s",
                subscription_id,
            )

    return created_count


def list_charge_events(user_id, start_date, end_date):
    start = datetime.combine(
        start_date,
        time.min,
        tzinfo=MOSCOW_TZ,
    )

    end = datetime.combine(
        end_date + timedelta(days=1),
        time.min,
        tzinfo=MOSCOW_TZ,
    )

    return list(
        ChargeEvent.objects.filter(
            user_id=user_id,
            charged_at__gte=start,
            charged_at__lt=end,
        ).values(
            "charged_at",
            "amount",
            "currency",
            "category_name_snapshot",
        )
    )


__all__ = [
    "get_reminder_candidates",
    "SubscriptionService",
    "get_subscription_service",
    "CategoryService",
    "get_category_service",
    "process_due_charges",
    "list_charge_events",
]
