import re
from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol

from core.domain.currencies import DEFAULT_CURRENCY
from core.domain.exceptions import (
    AuthenticationRequiredError,
    ValidationError,
)


EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PASSWORD_RE = re.compile(r"^[A-Za-z0-9]{8,30}$")


@dataclass(frozen=True)
class UserDTO:
    id: int
    email: str
    base_currency: str
    monthly_limit: Decimal | None


class AccountRepository(Protocol):
    def create(self, email: str, password: str) -> UserDTO:
        ...

    def get_profile(self, user_id: int) -> UserDTO:
        ...


class SessionStore(Protocol):
    def authenticate(
        self,
        email: str,
        password: str,
    ) -> int | None:
        ...

    def logout(self) -> None:
        ...


class AccountService:
    def __init__(
        self,
        repository: AccountRepository,
        session: SessionStore,
    ):
        self._repository = repository
        self._session = session

    def register(
        self,
        email: str,
        password: str,
        password_confirm: str,
    ) -> UserDTO:
        email = email.strip().lower()

        if not EMAIL_RE.fullmatch(email) or len(email) > 254:
            raise ValidationError(
                "Некорректный адрес",
                fields={"email": ["Некорректный адрес"]},
            )

        if not PASSWORD_RE.fullmatch(password):
            message = (
                "Пароль должен содержать не менее 8 "
                "и не более 30 латинских символов"
            )
            raise ValidationError(
                message,
                fields={"password": [message]},
            )

        if password != password_confirm:
            raise ValidationError(
                "Пароли не совпадают",
                fields={
                    "password_confirm": ["Пароли не совпадают"]
                },
            )

        return self._repository.create(email, password)

    def authenticate(
        self,
        email: str,
        password: str,
    ) -> UserDTO:
        email = email.strip().lower()

        user_id = self._session.authenticate(email, password)

        if user_id is None:
            raise AuthenticationRequiredError(
                "Неверный e-mail или пароль"
            )

        return self._repository.get_profile(user_id)

    def get_profile(self, user_id: int) -> UserDTO:
        return self._repository.get_profile(user_id)

    def logout(self) -> None:
        self._session.logout()