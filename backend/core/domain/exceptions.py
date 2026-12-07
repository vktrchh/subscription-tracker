
from collections.abc import Mapping, Sequence


class CoreError(Exception):
    """Базовое исключение приложения."""

    code = "internal_error"
    status_code = 500

    def __init__(
        self,
        detail: str,
        *,
        fields: Mapping[str, Sequence[str]] | None = None,
    ) -> None:
        super().__init__(detail)

        self.detail = detail
        self.fields = {
            name: list(messages)
            for name, messages in (fields or {}).items()
        }


class ValidationError(CoreError):
    """Ошибка проверки входных данных."""

    code = "validation_error"
    status_code = 400


class AuthenticationRequiredError(CoreError):
    """Пользователь не прошел аутентификацию."""

    code = "authentication_required"
    status_code = 401


class AccessDeniedError(CoreError):
    """Недостаточно прав для выполнения операции."""

    code = "permission_denied"
    status_code = 403


class NotFoundError(CoreError):
    """Запрашиваемая сущность не найдена."""

    code = "not_found"
    status_code = 404


class ConflictError(CoreError):
    """Операция невозможна в текущем состоянии."""

    code = "conflict"
    status_code = 409


class ServiceUnavailableError(CoreError):
    """Внешний сервис временно недоступен."""

    code = "service_unavailable"
    status_code = 503
