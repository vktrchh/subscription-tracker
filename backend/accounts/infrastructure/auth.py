from uuid import uuid4

from django.contrib.auth import (
    authenticate,
    get_user_model,
    login,
    logout,
)
from django.contrib.auth.hashers import make_password
from django.db import IntegrityError, transaction

from accounts.application.account_service import UserDTO
from accounts.application.settings_service import UserSettingsService
from accounts.infrastructure.settings_repository import (
    DjangoUserSettingsRepository,
)
from accounts.models import UserSettings
from core.domain.exceptions import (
    AuthenticationRequiredError,
    ValidationError,
)


def find_active_user_by_email(email: str):
    users = list(
        get_user_model().objects.filter(
            email__iexact=email.strip(),
            is_active=True,
        )[:2]
    )

    return users[0] if len(users) == 1 else None


class DjangoAccountRepository:
    def create(
        self,
        email: str,
        password: str,
    ) -> UserDTO:
        users = get_user_model().objects

        try:
            with transaction.atomic():
                if users.filter(email__iexact=email).exists():
                    self._raise_duplicate_email()

                user = users.create_user(
                    username=f"account-{uuid4().hex}",
                    email=email,
                    password=password,
                )

                UserSettings.objects.create(
                    user=user,
                )

        except IntegrityError:
            if users.filter(email__iexact=email).exists():
                self._raise_duplicate_email()

            raise

        return self.get_profile(user.id)

    def get_profile(self, user_id: int) -> UserDTO:
        user = get_user_model().objects.filter(
            pk=user_id,
            is_active=True,
        ).first()

        if user is None:
            raise AuthenticationRequiredError(
                "Необходимо войти в систему."
            )

        settings = UserSettingsService(
            repository=DjangoUserSettingsRepository(),
        ).get_settings(user_id)

        return UserDTO(
            id=user.id,
            email=user.email,
            base_currency=settings.base_currency,
            monthly_limit=settings.monthly_limit,
        )

    @staticmethod
    def _raise_duplicate_email():
        message = "Пользователь с таким адресом уже существует"

        raise ValidationError(
            message,
            fields={"email": [message]},
        )


class DjangoSessionStore:
    def __init__(self, request):
        self._request = request

    def authenticate(
        self,
        email: str,
        password: str,
    ) -> int | None:
        user = find_active_user_by_email(email)

        if user is None:
            make_password(password)
            return None

        authenticated = authenticate(
            self._request,
            username=user.username,
            password=password,
        )

        if authenticated is None:
            return None

        login(self._request, authenticated)

        return authenticated.id

    def logout(self) -> None:
        logout(self._request)