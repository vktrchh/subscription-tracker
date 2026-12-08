from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class NotificationDeliveryResult:
    success: bool
    error: str | None = None


class NotificationGateway(Protocol):

    def send(
        self,
        *,
        recipient: str,
        subject: str,
        message: str,
    ) -> NotificationDeliveryResult:
        ...