
from datetime import date
from decimal import Decimal

from core.domain.exceptions import NotFoundError
from subscriptions.application.repositories import (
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
        trial_ends_on: date | None = None,
        cost_after_trial: Decimal | None = None,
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
            trial_ends_on=trial_ends_on,
            cost_after_trial=cost_after_trial,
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
