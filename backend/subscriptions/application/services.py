from datetime import date
from typing import Any, Mapping, Sequence

from core.application.ports import AuditLogger, Clock, UnitOfWork
from core.domain.exceptions import NotFoundError

from subscriptions.application.repositories import (
    CategoryRecord,
    CategoryRepository,
    SubscriptionRecord,
    SubscriptionRepository,
)


class SubscriptionService:
    """Сервис управления подписками."""

    ENTITY_TYPE = "subscription"

    def __init__(
        self,
        *,
        subscriptions: SubscriptionRepository,
        unit_of_work: UnitOfWork,
        clock: Clock,
        audit_logger: AuditLogger,
    ) -> None:
        self._subscriptions = subscriptions
        self._unit_of_work = unit_of_work
        self._clock = clock
        self._audit_logger = audit_logger

    def list(
            self,
            *,
            owner_id: int,
    ) -> Sequence[SubscriptionRecord]:
        """Возвращает подписки владельца."""
        return self._subscriptions.list_by_owner(owner_id)

    def list_for_calc(
            self,
            *,
            user_id: int,
    ) -> Sequence[SubscriptionRecord]:
        """Возвращает собственные и принятые общие подписки."""
        return self._subscriptions.list_for_calc(user_id)

    def get(
            self,
            *,
            owner_id: int,
            subscription_id: int,
    ) -> SubscriptionRecord:
        """Возвращает подписку владельца по идентификатору."""
        return self._get_owned_subscription(
            subscription_id=subscription_id,
            owner_id=owner_id,
        )

    def cancel(
            self,
            *,
            owner_id: int,
            subscription_id: int,
            cancelled_on: date,
    ) -> SubscriptionRecord:
        """Отменяет подписку с указанием даты отмены."""
        return self.update(
            owner_id=owner_id,
            subscription_id=subscription_id,
            data={
                "status": "отменена",
                "cancelled_on": cancelled_on,
            },
        )

    def create(
        self,
        *,
        owner_id: int,
        data: Mapping[str, Any],
    ) -> SubscriptionRecord:

        with self._unit_of_work:
            subscription = self._subscriptions.create(
                owner_id=owner_id,
                name=data["name"],
                cost=data["cost"],
                currency=data["currency"],
                periodicity=data["periodicity"],
                next_charge_date=data["next_charge_date"],
                custom_interval_days=data.get("custom_interval_days"),
                category_id=data.get("category_id"),
                status=data.get("status", "активна"),
                trial_ends_on=data.get("trial_ends_on"),
                cost_after_trial=data.get("cost_after_trial"),
                cancelled_on=data.get("cancelled_on"),
                is_shared=data.get("is_shared", False),
                split_type=data.get("split_type", "Не делится"),
            )

            self._log_audit(
                user_id=owner_id,
                subscription_id=subscription.id,
                action="create",
            )

        return subscription

    def update(
        self,
        *,
        owner_id: int,
        subscription_id: int,
        data: Mapping[str, Any],
    ) -> SubscriptionRecord:

        with self._unit_of_work:
            subscription = self._get_owned_subscription(
                subscription_id=subscription_id,
                owner_id=owner_id,
            )

            changes = {
                field: value
                for field, value in data.items()
                if getattr(subscription, field) != value
            }

            if not changes:
                return subscription

            previous_status = subscription.status

            for field, value in changes.items():
                setattr(subscription, field, value)

            updated = self._subscriptions.save(subscription)

            action = (
                "status_change"
                if previous_status != updated.status
                else "update"
            )

            self._log_audit(
                user_id=owner_id,
                subscription_id=updated.id,
                action=action,
            )

        return updated

    def change_status(
        self,
        *,
        owner_id: int,
        subscription_id: int,
        status: str,
    ) -> SubscriptionRecord:

        return self.update(
            owner_id=owner_id,
            subscription_id=subscription_id,
            data={"status": status},
        )

    def delete(
        self,
        *,
        owner_id: int,
        subscription_id: int,
    ) -> None:

        with self._unit_of_work:
            subscription = self._get_owned_subscription(
                subscription_id=subscription_id,
                owner_id=owner_id,
            )

            self._log_audit(
                user_id=owner_id,
                subscription_id=subscription.id,
                action="delete",
            )

            self._subscriptions.delete(
                subscription_id,
                owner_id=owner_id,
            )

    def _get_owned_subscription(
        self,
        *,
        subscription_id: int,
        owner_id: int,
    ) -> SubscriptionRecord:

        subscription = self._subscriptions.get_by_id(
            subscription_id,
            owner_id=owner_id,
        )

        if subscription is None:
            raise NotFoundError("Подписка не найдена.")

        return subscription

    def _log_audit(
        self,
        *,
        user_id: int,
        subscription_id: int,
        action: str,
    ) -> None:

        self._audit_logger.log(
            user_id=user_id,
            entity_type=self.ENTITY_TYPE,
            entity_id=subscription_id,
            action=action,
            timestamp=self._clock.now(),
        )



class CategoryService:
    """Сервис управления категориями."""

    def __init__(
        self,
        *,
        categories: CategoryRepository,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._categories = categories
        self._unit_of_work = unit_of_work

    def create(
        self,
        *,
        owner_id: int,
        name: str,
    ) -> CategoryRecord:
        """Создаёт категорию пользователя."""
        with self._unit_of_work:
            return self._categories.create(
                owner_id=owner_id,
                name=name,
            )

    def list(
        self,
        *,
        owner_id: int,
    ) -> Sequence[CategoryRecord]:
        """Возвращает категории пользователя."""
        return self._categories.list_by_owner(owner_id)

