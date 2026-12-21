from decimal import Decimal

from accounts.application.settings_service import (
    UserSettingsDTO,
    UserSettingsRepository,
)
from accounts.models import UserSettings


class DjangoUserSettingsRepository(UserSettingsRepository):

    def get_by_user_id(
        self,
        user_id: int,
    ) -> UserSettingsDTO | None:

        settings = UserSettings.objects.filter(
            user_id=user_id,
        ).first()

        if settings is None:
            return None

        return self._to_dto(settings)

    def update_monthly_limit(
        self,
        user_id: int,
        limit: Decimal | None,
    ) -> UserSettingsDTO:

        settings, _ = UserSettings.objects.update_or_create(
            user_id=user_id,
            defaults={"monthly_limit": limit},
        )

        return self._to_dto(settings)

    @staticmethod
    def _to_dto(settings: UserSettings) -> UserSettingsDTO:
        return UserSettingsDTO(
            user_id=settings.user_id,
            base_currency=settings.base_currency,
            monthly_limit=settings.monthly_limit,
        )