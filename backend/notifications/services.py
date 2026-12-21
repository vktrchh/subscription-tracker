from datetime import timedelta
from django.utils import timezone

from django.db import transaction
from django.db.models import Q, F

from core.infrastructure.clock import SystemClock
from subscriptions.models import Subscription, SubscriptionMember
from .gateway import NotificationGateway
from notifications.models import Notification, Reminder


def send_due_reminders():
    """
    Job 2: формирование и отправка напоминаний.
    """
    now = SystemClock.now()
    subs = Subscription.objects.filter(
        is_active=True,
        next_charge_date__lte=now + now.utcoffset() + __import__("datetime").timedelta(days=3),
    )
    sent = 0
    with transaction.atomic():
        for sub in subs:
            period_key = f"reminder:{sub.id}:{sub.next_charge_date.date().isoformat()}"
            reminder, created = Reminder.objects.get_or_create(
                subscription=sub,
                period_key=period_key,
                defaults={"scheduled_for": sub.next_charge_date},
            )
            if created:
                Notification.objects.create(
                    user=sub.user,
                    type="reminder",
                    payload={"subscription_id": sub.id},
                    status="pending",
                )
                sent += 1
    return sent


def resend_undelivered_notifications():
    return NotificationService.deliver_due()

class NotificationService:
    @staticmethod
    def schedule_charge_reminders(today=None) -> int:
        today = today or timezone.localdate()
        target = today + timedelta(days=1)
        created = 0
        qs = Subscription.objects.filter(
            status=Subscription.Status.ACTIVE,
            next_charge_date=target,
        ).select_related("owner")
        for sub in qs:
            amount = sub.cost if not sub.trial_ends_on else sub.cost
            msg = (
                f"Завтра ({sub.next_charge_date:%d.%m.%Y}) спишется "
                f"{amount} {sub.currency} за «{sub.name}»."
            )
            NotificationGateway.create_reminder(
                user=sub.owner,
                notif_type=Notification.Type.CHARGE_REMINDER,
                subscription=sub,
                period_key=sub.next_charge_date.isoformat(),
                due_at=timezone.now(),
                message=msg,
            )
            created += 1
        return created

    @staticmethod
    def schedule_trial_reminders(today=None) -> int:
        today = today or timezone.localdate()
        target = today + timedelta(days=1)
        created = 0
        qs = Subscription.objects.filter(
            status=Subscription.Status.ACTIVE,
            trial_ends_on=target,
        ).select_related("owner")
        for sub in qs:
            price = sub.cost_after_trial if sub.cost_after_trial is not None else sub.cost
            msg = (
                f"Завтра ({sub.trial_ends_on:%d.%m.%Y}) заканчивается пробный период "
                f"«{sub.name}». Далее — {price} {sub.currency}."
            )
            NotificationGateway.create_reminder(
                user=sub.owner,
                notif_type=Notification.Type.TRIAL_END_REMINDER,
                subscription=sub,
                period_key=sub.trial_ends_on.isoformat(),
                due_at=timezone.now(),
                message=msg,
            )
            created += 1
        return created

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