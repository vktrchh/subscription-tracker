from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from .models import Notification, NotificationPreference


class NotificationGateway:
    @classmethod
    def create_reminder(
        cls,
        *,
        user,
        notif_type: str,
        subscription,
        period_key: str,
        due_at,
        message: str,
    ) -> Notification:
        obj, _ = Notification.objects.get_or_create(
            subscription=subscription,
            type=notif_type,
            period_key=period_key,
            defaults={
                "user": user,
                "due_at": due_at,
                "message": message,
                "status": Notification.Status.PENDING,
            },
        )
        return obj

    @classmethod
    def create_event(
        cls,
        *,
        user,
        notif_type: str,
        subscription=None,
        message: str = "",
    ) -> Notification:
        return Notification.objects.create(
            user=user,
            type=notif_type,
            subscription=subscription,
            period_key=None,
            due_at=timezone.now(),
            message=message,
            status=Notification.Status.PENDING,
        )

    @classmethod
    def deliver(cls, notification: Notification) -> bool:
        if notification.status not in (
                Notification.Status.PENDING,
                Notification.Status.FAILED,
        ):
            return False

        if notification.attempts >= notification.max_attempts:
            return False

        if (
                notification.next_attempt_at
                and notification.next_attempt_at > timezone.now()
        ):
            return False

        user = notification.user

        pref, _ = NotificationPreference.objects.get_or_create(
            user=user
        )

        if not pref.reminders_enabled and notification.type in (
                Notification.Type.CHARGE_REMINDER,
                Notification.Type.TRIAL_END_REMINDER,
        ):
            notification.status = Notification.Status.SKIPPED
            notification.next_attempt_at = None
            notification.save(
                update_fields=["status", "next_attempt_at"]
            )
            return False

        notification.attempts += 1

        try:
            if not user.email:
                raise ValueError("Email не задан")

            sent = send_mail(
                subject=cls._subject(notification),
                message=notification.message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )

            if sent != 1:
                raise RuntimeError("Уведомление не доставлено")

        except Exception as exc:
            notification.status = Notification.Status.FAILED
            notification.last_error = str(exc)

            if notification.attempts < notification.max_attempts:
                notification.next_attempt_at = (
                        timezone.now() + Notification.RETRY_INTERVAL
                )
            else:
                notification.next_attempt_at = None

            notification.save(
                update_fields=[
                    "status",
                    "attempts",
                    "last_error",
                    "next_attempt_at",
                ]
            )

            return False

        notification.status = Notification.Status.SENT
        notification.sent_at = timezone.now()
        notification.last_error = None
        notification.next_attempt_at = None

        notification.save(
            update_fields=[
                "status",
                "sent_at",
                "attempts",
                "last_error",
                "next_attempt_at",
            ]
        )

        return True

    @staticmethod
    def _subject(notification: Notification) -> str:
        return {
            Notification.Type.CHARGE_REMINDER: "Скоро списание по подписке",
            Notification.Type.TRIAL_END_REMINDER: "Пробный период заканчивается",
            Notification.Type.COST_CHANGED: "Изменение стоимости подписки",
            Notification.Type.MEMBER_LEFT: "Участник покинул подписку",
        }.get(notification.type, "Уведомление")