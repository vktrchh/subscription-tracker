from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol

from core.domain.currencies import DEFAULT_CURRENCY
from core.domain.exceptions import ValidationError


@dataclass(frozen=True)
class UserSettingsDTO:
    user_id: int
    base_currency: str
    monthly_limit: Decimal | None


class UserSettingsRepository(Protocol):

    def get_by_user_id(
        self,
        user_id: int,
    ) -> UserSettingsDTO | None:
        ...

    def update_monthly_limit(
        self,
        user_id: int,
        limit: Decimal | None,
    ) -> UserSettingsDTO:
        ...


class UserSettingsService:

    def __init__(self, repository: UserSettingsRepository):
        self._repository = repository

    def get_settings(self, user_id: int) -> UserSettingsDTO:
        settings = self._repository.get_by_user_id(user_id)

        if settings is not None:
            return settings

        return UserSettingsDTO(
            user_id=user_id,
            base_currency=DEFAULT_CURRENCY,
            monthly_limit=None,
        )

    def set_monthly_limit(
        self,
        user_id: int,
        limit: Decimal | None,
    ) -> UserSettingsDTO:

        if limit is not None:
            if (
                not limit.is_finite()
                or limit < Decimal("0.01")
                or limit > Decimal("999999999.99")
            ):
                raise ValidationError(
                    "Некорректная сумма месячного лимита."
                )

            if limit != limit.quantize(Decimal("0.01")):
                raise ValidationError(
                    "Допускается не более двух знаков после запятой."
                )

            limit = limit.quantize(Decimal("0.01"))

        return self._repository.update_monthly_limit(
            user_id,
            limit,
        )