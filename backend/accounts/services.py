import re
from dataclasses import dataclass
from typing import Protocol

from accounts.application.settings_service import UserSettingsService
from accounts.infrastructure.settings_repository import (
    DjangoUserSettingsRepository,
)

from core.domain.currencies import (
    DEFAULT_CURRENCY,
    SUPPORTED_CURRENCIES,
)

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_PASSWORD_RE = re.compile(r"^[A-Za-z0-9]{8,30}$")


class AccountError(Exception):
    pass

class ValidationError(AccountError):
    pass

class EmailAlreadyExistsError(AccountError):
    pass

class InvalidCredentialsError(AccountError):
    pass

class AuthenticationRequiredError(AccountError):
    pass

class AccessDeniedError(AccountError):
    pass


def validate_email(email: str) -> str:
    if not email or not email.strip():
        raise ValidationError("Некорректный адрес")
    email = email.strip().lower()
    if "@" not in email or not _EMAIL_RE.match(email):
        raise ValidationError("Некорректный адрес'")
    return email

def validate_password(password: str, password_confirm: str | None = None) -> None:
    if not password:
        raise ValidationError("Пароль должен содержать не менее 8 и не более 30 латинских символов")
    if not _PASSWORD_RE.match(password):
        raise ValidationError(
            "Пароль должен содержать не менее 8 и не более 30 латинских символов"
        )
    if password_confirm is not None and password != password_confirm:
        raise ValidationError("Пароли не совпадают")

def validate_currency(currency: str) -> str:
    if currency is None or not isinstance(currency, str) or not currency.strip():
        return DEFAULT_CURRENCY
    normalized = currency.strip().upper()
    if normalized not in SUPPORTED_CURRENCIES:
        raise ValidationError("Валюта не поддерживается")
    return normalized

class User(Protocol):
    id: int
    email: str
    password_hash: str
    base_currency: str
    is_active: bool


class UserRepository(Protocol):
    def get_by_email(self, email: str) -> User | None: ...
    def get_by_id(self, user_id: int) -> User | None: ...
    def create(self, *, email: str, password_hash: str, base_currency: str) -> User: ...
    def update_base_currency(self, user_id: int, currency: str) -> None: ...
    def delete(self, user_id: int) -> None: ...

class PasswordHasher(Protocol):
    def hash(self, password: str) -> str: ...
    def verify(self, password: str, password_hash: str) -> bool: ...


class SessionStore(Protocol):
    def login(self, user_id: int) -> None: ...
    def logout(self) -> None: ...
    def current_user_id(self) -> int | None: ...


class UnitOfWork(Protocol):
    def __enter__(self): ...
    def __exit__(self, exc_type, exc, tb): ...


class AuditLogger(Protocol):
    def log(self, event: str, **fields) -> None: ...

@dataclass(frozen=True)
class UserDTO:
    id: int
    email: str
    base_currency: str


class AccountService:
    def __init__(self, user_repository, password_hasher, unit_of_work, audit_logger):
        self._users = user_repository
        self._hasher = password_hasher
        self._uow = unit_of_work
        self._audit = audit_logger
        self._session = SessionStore()


    def register(
        self,
        email: str,
        password: str,
        password_confirm: str,
        base_currency: str | None = None,
    ) -> UserDTO:
        email = validate_email(email)
        validate_password(password, password_confirm)
        currency = validate_currency(base_currency)

        if self._users.get_by_email(email) is not None:
            raise EmailAlreadyExistsError(
                "Пользователь с таким адресом уже существует"
            )

        password_hash = self._hasher.hash(password)

        with self._uow:
            user = self._users.create(
                email=email,
                password_hash=password_hash,
                base_currency=currency,
            )

        self._audit.log(
            event="account_registered",
            user_id=user.id,
            email=user.email,
            at=self._clock.now(),
        )

        return UserDTO(id=user.id, email=user.email, base_currency=user.base_currency)

    def authenticate(self, email: str, password: str) -> UserDTO:
        try:
            email_norm = validate_email(email)
        except ValidationError:
            raise InvalidCredentialsError("Неверный e-mail или пароль") from None

        user = self._users.get_by_email(email_norm)
        if user is None or not user.is_active:
            raise InvalidCredentialsError("Неверный e-mail или пароль")
        if not self._hasher.verify(password, user.password_hash):
            raise InvalidCredentialsError("Неверный e-mail или пароль")

        self._session.login(user.id)
        self._audit.log("account_login", user_id=user.id, email=user.email)
        return UserDTO(id=user.id, email=user.email, base_currency=user.base_currency)

    def logout(self, user) -> None:
        if user is None:
            raise AuthenticationRequiredError()
        self._session.logout()
        self._audit.log("account_logout", user_id=getattr(user, "id", None))

    def set_base_currency(self, user, currency: str) -> UserDTO:
        if user is None:
            raise AuthenticationRequiredError()
        new_currency = validate_currency(currency)
        with self._uow:
            self._users.update_base_currency(user.id, new_currency)
        self._audit.log(
            "account_base_currency_changed",
            user_id=user.id,
            from_currency=user.base_currency,
            to_currency=new_currency,
        )
        return UserDTO(id=user.id, email=user.email, base_currency=new_currency)

    def delete_account(self, user) -> None:
        if user is None:
            raise AuthenticationRequiredError()
        with self._uow:
            self._users.delete(user.id)
        self._session.logout()
        self._audit.log("account_deleted", user_id=user.id, email=user.email)



def get_user_settings_service() -> UserSettingsService:
    return UserSettingsService(
        repository=DjangoUserSettingsRepository(),
    )

def get_user_by_email(email: str):
    from django.contrib.auth import get_user_model

    users = list(
        get_user_model().objects.filter(
            email__iexact=email.strip(),
            is_active=True,
        )[:2]
    )

    return users[0] if len(users) == 1 else None