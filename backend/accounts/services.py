from accounts.application.account_service import AccountService
from accounts.application.settings_service import UserSettingsService
from accounts.infrastructure.auth import (
    DjangoAccountRepository,
    DjangoSessionStore,
    find_active_user_by_email,
)
from accounts.infrastructure.settings_repository import (
    DjangoUserSettingsRepository,
)


def get_account_service(request) -> AccountService:
    return AccountService(
        repository=DjangoAccountRepository(),
        session=DjangoSessionStore(request),
    )


def get_user_settings_service() -> UserSettingsService:
    return UserSettingsService(
        repository=DjangoUserSettingsRepository(),
    )


def get_user_by_email(email: str):
    return find_active_user_by_email(email)