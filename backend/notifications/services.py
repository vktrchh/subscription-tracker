from datetime import timedelta
from django.utils import timezone

from zoneinfo import ZoneInfo
from subscriptions.services import get_reminder_candidates

from django.db import transaction
from django.db.models import Q, F

from core.infrastructure.clock import SystemClock
from subscriptions.models import Subscription, SubscriptionMember
from .gateway import NotificationGateway
from notifications.models import Notification

def send_due_reminders() -> int:
    today = SystemClock.now().astimezone(
        ZoneInfo("Europe/Moscow")
    ).date()

    return (
        NotificationService.schedule_charge_reminders(today)
        + NotificationService.schedule_trial_reminders(today)
    )


def resend_undelivered_notifications():
    return NotificationService.deliver_due()

class NotificationService:
    @staticmethod
    def schedule_charge_reminders(today=None) -> int:
        today = today or SystemClock.now().astimezone(
            ZoneInfo("Europe/Moscow")
        ).date()

        target = today + timedelta(days=1)
        processed = 0

        for sub in get_reminder_candidates(target):
            amount = sub.cost

            if (
                    sub.trial_ends_on is not None
                    and target > sub.trial_ends_on
                    and sub.cost_after_trial is not None
            ):
                amount = sub.cost_after_trial

            msg = (
                f"Завтра ({target:%d.%m.%Y}) спишется "
                f"{amount:.2f} {sub.currency} за «{sub.name}»."
            )

            NotificationGateway.create_reminder(
                user=sub.owner,
                notif_type=Notification.Type.CHARGE_REMINDER,
                subscription=sub,
                period_key=target.isoformat(),
                due_at=SystemClock.now(),
                message=msg,
            )

            processed += 1

        return processed

    @staticmethod
    @staticmethod
    def schedule_trial_reminders(today=None) -> int:
        today = today or SystemClock.now().astimezone(
            ZoneInfo("Europe/Moscow")
        ).date()

        target = today + timedelta(days=1)
        processed = 0

        for sub in get_reminder_candidates(target, trial=True):
            price = (
                sub.cost_after_trial
                if sub.cost_after_trial is not None
                else sub.cost
            )

            msg = (
                f"Завтра ({target:%d.%m.%Y}) заканчивается "
                f"пробный период «{sub.name}». "
                f"Далее — {price:.2f} {sub.currency}."
            )

            NotificationGateway.create_reminder(
                user=sub.owner,
                notif_type=Notification.Type.TRIAL_END_REMINDER,
                subscription=sub,
                period_key=target.isoformat(),
                due_at=SystemClock.now(),
                message=msg,
            )

            processed += 1

        return processed

    @staticmethod
    def deliver_due() -> int:
        now = timezone.now()

        notifications = Notification.objects.filter(
            attempts__lt=F("max_attempts"),
        ).filter(
            Q(
                status=Notification.Status.PENDING,
                due_at__lte=now,
            )
            | Q(
                status=Notification.Status.FAILED,
                next_attempt_at__lte=now,
            )
            | Q(
                status=Notification.Status.FAILED,
                next_attempt_at__isnull=True,
            )
        ).select_related("user").order_by("due_at", "id")

        sent = 0

        for notification in notifications:
            if NotificationGateway.deliver(notification):
                sent += 1

        return sent


    @staticmethod
    @staticmethod
    def notify_member_left(member, remaining):
        subscription = member.subscription

        for user, share in remaining:
            NotificationGateway.create_event(
                user=user,
                notif_type=Notification.Type.MEMBER_LEFT,
                subscription=subscription,
                message=(
                    f"Участник {member.user.email} вышел "
                    f"из подписки «{subscription.name}». "
                    f"Ваша новая доля: "
                    f"{share:.2f} {subscription.currency}."
                ),
            )

    @staticmethod
    def notify_cost_changed(subscription: Subscription, old_cost, new_cost) -> None:
        members = SubscriptionMember.objects.filter(
            subscription=subscription,
            status=SubscriptionMember.Status.ACTIVE,
        ).select_related("user")
        for m in members:
            NotificationGateway.create_event(
                user=m.user,
                notif_type=Notification.Type.COST_CHANGED,
                subscription=subscription,
                message=(
                    f"Стоимость подписки «{subscription.name}» изменилась: "
                    f"{old_cost} → {new_cost} {subscription.currency}."
                ),
            )

    @staticmethod
    def send_invite(member):
        NotificationGateway.create_event(
            user=member.user,
            notif_type=Notification.Type.INVITE,
            subscription=member.subscription,
            message=(
                f"Вас пригласили в общую подписку "
                f"«{member.subscription.name}». "
                "Примите или отклоните приглашение в приложении."
            ),
        )

    @staticmethod
    def send_accepted(member):
        NotificationGateway.create_event(
            user=member.subscription.owner,
            notif_type=Notification.Type.ACCEPTED,
            subscription=member.subscription,
            message=(
                f"Пользователь {member.user.email} принял "
                f"приглашение в «{member.subscription.name}»."
            ),
        )

    @staticmethod
    def send_declined(member):
        NotificationGateway.create_event(
            user=member.subscription.owner,
            notif_type=Notification.Type.DECLINED,
            subscription=member.subscription,
            message=(
                f"Пользователь {member.user.email} отклонил "
                f"приглашение в «{member.subscription.name}»."
            ),
        )

    @staticmethod
    def send_member_removed(member):
        NotificationGateway.create_event(
            user=member.user,
            notif_type=Notification.Type.MEMBER_REMOVED,
            subscription=member.subscription,
            message=(
                f"Вы больше не участвуете в подписке "
                f"«{member.subscription.name}»."
            ),
        )