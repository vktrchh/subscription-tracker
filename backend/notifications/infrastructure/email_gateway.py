import logging

from django.conf import settings
from django.core.mail import send_mail

from notifications.application.ports import (
    NotificationDeliveryResult,
)


logger = logging.getLogger(__name__)


class DjangoEmailNotificationGateway:

    def send(
        self,
        *,
        recipient: str,
        subject: str,
        message: str,
    ) -> NotificationDeliveryResult:

        try:
            sent_count = send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[recipient],
                fail_silently=False,
            )

        except Exception as exc:
            logger.exception("Notification email delivery failed")

            return NotificationDeliveryResult(
                success=False,
                error=str(exc) or type(exc).__name__,
            )

        if sent_count != 1:
            return NotificationDeliveryResult(
                success=False,
                error="Email backend did not confirm delivery.",
            )

        return NotificationDeliveryResult(
            success=True,
        )