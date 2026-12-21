from decimal import Decimal
from typing import Protocol, Sequence, Mapping, Any
from datetime import date, datetime



class CategoryRecord(Protocol):
    """Контракт данных категории."""

    id: int
    owner_id: int
    name: str


class SubscriptionRecord(Protocol):
    """Контракт данных подписки."""

    id: int
    owner_id: int

    name: str
    cost: Decimal
    currency: str
    periodicity: str
    custom_interval_days: int | None

    next_charge_date: date
    category_id: int | None
    status: str

    trial_ends_on: date | None
    cost_after_trial: Decimal | None
    cancelled_on: date | None

    is_shared: bool
    split_type: str


class SubscriptionRepository(Protocol):
    """Интерфейс репозитория подписок."""

    def get_by_id(
        self,
        subscription_id: int,
        *,
        owner_id: int,
    ) -> SubscriptionRecord | None:
        ...

    def list_by_owner(
        self,
        owner_id: int,
    ) -> Sequence[SubscriptionRecord]:
        ...

    def list_for_calc(
            self,
            user_id: int,
    ) -> Sequence[SubscriptionRecord]:
        ...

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
        ...

    def save(
        self,
        subscription: SubscriptionRecord,
    ) -> SubscriptionRecord:
        ...

    def delete(
        self,
        subscription_id: int,
        *,
        owner_id: int,
    ) -> None:
        ...


class CategoryRepository(Protocol):
    """Интерфейс репозитория категорий."""

    def get_by_id(
        self,
        category_id: int,
        *,
        owner_id: int,
    ) -> CategoryRecord | None:
        ...

    def list_by_owner(
        self,
        owner_id: int,
    ) -> Sequence[CategoryRecord]:
        ...

    def create(
        self,
        *,
        owner_id: int,
        name: str,
    ) -> CategoryRecord:
        ...

    def save(
        self,
        category: CategoryRecord,
    ) -> CategoryRecord:
        ...

    def delete(
        self,
        category_id: int,
        *,
        owner_id: int,
    ) -> None:
        ...


class AuditLogRepository(Protocol):
    """Интерфейс хранения записей аудита."""

    def create(
        self,
        *,
        user_id: int,
        entity_type: str,
        entity_id: int,
        action: str,
        timestamp: datetime,
    ) -> None:
        ...
