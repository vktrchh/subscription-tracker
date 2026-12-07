from datetime import timedelta

from django.utils import timezone

from subscriptions.models import Subscription, SubscriptionMember
from .gateway import NotificationGateway
from .models import Notification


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
        sent = 0
        for n in Notification.objects.filter(
            status=Notification.Status.PENDING, due_at__lte=now
        ).select_related("user"):
            if NotificationGateway.deliver(n):
                sent += 1
        return sent


    @staticmethod
    def notify_member_left(member: SubscriptionMember) -> None:
        sub = member.subscription
        NotificationGateway.create_event(
            user=sub.owner,
            notif_type=Notification.Type.MEMBER_LEFT,
            subscription=sub,
            message=f"Участник {member.user} вышел из подписки «{sub.name}».",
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