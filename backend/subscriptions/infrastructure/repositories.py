from subscriptions.models import AuditLog, Category, Subscription
from datetime import date, datetime
from decimal import Decimal
from django.db.models import Q, Prefetch
from subscriptions.models import SubscriptionMember

from core.domain.exceptions import NotFoundError
from subscriptions.application.repositories import (
    AuditLogRepository,
    CategoryRecord,
    CategoryRepository,
    SubscriptionRecord,
    SubscriptionRepository,
)
from subscriptions.models import Category, Subscription


class DjangoSubscriptionRepository(SubscriptionRepository):
    """ORM-реализация репозитория подписок."""

    def get_by_id(
        self,
        subscription_id: int,
        *,
        owner_id: int,
    ) -> SubscriptionRecord | None:
        return Subscription.objects.filter(
            pk=subscription_id,
            owner_id=owner_id,
        ).first()

    def list_by_owner(
        self,
        owner_id: int,
    ) -> list[SubscriptionRecord]:
        return list(
            Subscription.objects.filter(
                owner_id=owner_id,
            ).select_related("category")
        )

    def list_for_calc(
            self,
            user_id: int,
    ) -> list[SubscriptionRecord]:
        return list(
            Subscription.objects.filter(
                Q(owner_id=user_id)
                | Q(
                    is_shared=True,
                    members__user_id=user_id,
                    members__status=SubscriptionMember.Status.ACTIVE,
                )
            )
            .distinct()
            .select_related("category", "owner")
            .prefetch_related(
                Prefetch(
                    "members",
                    queryset=SubscriptionMember.objects.filter(
                        status=SubscriptionMember.Status.ACTIVE,
                    ).select_related("user").order_by("id"),
                    to_attr="calc_members",
                )
            )
        )

    def create(
            self,
            *,
            owner_id: int,
            name: str,
            cost: Decimal,
            currency: str,
            periodicity: str,
            next_charge_date: date,
            custom_interval_days: int | None = None,
            category_id: int | None = None,
            status: str = "активна",
            trial_ends_on: date | None = None,
            cost_after_trial: Decimal | None = None,
            cancelled_on: date | None = None,
            is_shared: bool = False,
            split_type: str = "Не делится",
    ) -> SubscriptionRecord:

        if category_id is not None:
            category_exists = Category.objects.filter(
                pk=category_id,
                owner_id=owner_id,
            ).exists()

            if not category_exists:
                raise NotFoundError("Категория не найдена.")

        return Subscription.objects.create(
            owner_id=owner_id,
            name=name,
            cost=cost,
            currency=currency,
            periodicity=periodicity,
            next_charge_date=next_charge_date,
            custom_interval_days=custom_interval_days,
            category_id=category_id,
            status=status,
            trial_ends_on=trial_ends_on,
            cost_after_trial=cost_after_trial,
            cancelled_on=cancelled_on,
            is_shared=is_shared,
            split_type=split_type,
        )

    def save(
        self,
        subscription: SubscriptionRecord,
    ) -> SubscriptionRecord:
        instance = Subscription.objects.filter(
            pk=subscription.id,
            owner_id=subscription.owner_id,
        ).first()

        if instance is None:
            raise NotFoundError("Подписка не найдена.")

        if subscription.category_id is not None:
            category_exists = Category.objects.filter(
                pk=subscription.category_id,
                owner_id=subscription.owner_id,
            ).exists()

            if not category_exists:
                raise NotFoundError("Категория не найдена.")

        fields = (
            "name",
            "cost",
            "currency",
            "periodicity",
            "custom_interval_days",
            "next_charge_date",
            "category_id",
            "status",
            "trial_ends_on",
            "cost_after_trial",
            "cancelled_on",
            "is_shared",
            "split_type",
        )

        for field in fields:
            setattr(instance, field, getattr(subscription, field))

        instance.save(update_fields=[*fields, "updated_at"])

        return instance

    def delete(
        self,
        subscription_id: int,
        *,
        owner_id: int,
    ) -> None:
        deleted_count, _ = Subscription.objects.filter(
            pk=subscription_id,
            owner_id=owner_id,
        ).delete()

        if deleted_count == 0:
            raise NotFoundError("Подписка не найдена.")


class DjangoCategoryRepository(CategoryRepository):
    """ORM-реализация репозитория категорий."""

    def get_by_id(
        self,
        category_id: int,
        *,
        owner_id: int,
    ) -> CategoryRecord | None:
        return Category.objects.filter(
            pk=category_id,
            owner_id=owner_id,
        ).first()

    def list_by_owner(
        self,
        owner_id: int,
    ) -> list[CategoryRecord]:
        return list(
            Category.objects.filter(owner_id=owner_id)
        )

    def create(
        self,
        *,
        owner_id: int,
        name: str,
    ) -> CategoryRecord:
        return Category.objects.create(
            owner_id=owner_id,
            name=name,
        )

    def save(
        self,
        category: CategoryRecord,
    ) -> CategoryRecord:
        instance = Category.objects.filter(
            pk=category.id,
            owner_id=category.owner_id,
        ).first()

        if instance is None:
            raise NotFoundError("Категория не найдена.")

        instance.name = category.name
        instance.save(update_fields=["name"])

        return instance

    def delete(
        self,
        category_id: int,
        *,
        owner_id: int,
    ) -> None:
        deleted_count, _ = Category.objects.filter(
            pk=category_id,
            owner_id=owner_id,
        ).delete()

        if deleted_count == 0:
            raise NotFoundError("Категория не найдена.")

class DjangoAuditLogRepository(AuditLogRepository):
    """ORM-реализация репозитория журнала аудита."""

    def create(
        self,
        *,
        user_id: int,
        entity_type: str,
        entity_id: int,
        action: str,
        timestamp: datetime,
    ) -> None:
        AuditLog.objects.create(
            user_id=user_id,
            entity_type=entity_type,
            entity_id=entity_id,
            operation=action,
            timestamp=timestamp,
        )
