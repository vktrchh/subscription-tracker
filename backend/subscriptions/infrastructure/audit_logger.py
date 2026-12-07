from datetime import datetime

from core.application.ports import AuditLogger
from subscriptions.application.repositories import AuditLogRepository


class DjangoAuditLogger(AuditLogger):
    """Реализация AuditLogger через Django ORM-репозиторий."""

    def __init__(
        self,
        repository: AuditLogRepository,
    ) -> None:
        self._repository = repository

    def log(
        self,
        *,
        user_id: int,
        entity_type: str,
        entity_id: int,
        action: str,
        timestamp: datetime,
    ) -> None:
        self._repository.create(
            user_id=user_id,
            entity_type=entity_type,
            entity_id=entity_id,
            action=action,
            timestamp=timestamp,
        )