from datetime import date, datetime
from decimal import Decimal
from types import TracebackType
from typing import Protocol, Self
from uuid import UUID


class Clock(Protocol):
    """
    Интерфейс получения текущего времени.

    Реализация должна возвращать timezone-aware datetime в UTC.
    """

    def now(self) -> datetime:
        ...


class UnitOfWork(Protocol):
    """
    Интерфейс управления транзакцией.

    Границы транзакции соответствуют одному методу сервиса.
    """

    def __enter__(self) -> Self:
        ...

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> bool | None:
        ...


class AuditLogger(Protocol):
    """
    Интерфейс журналирования операций изменения данных.
    """

    def log(
        self,
        *,
        user_id: int,
        entity_type: str,
        entity_id: int,
        action: str,
        timestamp: datetime,
    ) -> None:
        ...


class IdGenerator(Protocol):
    """
    Интерфейс генерации идентификаторов.
    """

    def generate(self) -> UUID:
        ...

class ExchangeRateGatewayError(Exception):
    """Базовая ошибка шлюза получения валютных курсов."""

class ExchangeRateGateway(Protocol):
    """
    Интерфейс получения валютных курсов
    от внешнего поставщика.
    """

    def fetch_latest(
            self,
            base_currency: str,
    ) -> dict[str, tuple[date, Decimal]]:
        ...