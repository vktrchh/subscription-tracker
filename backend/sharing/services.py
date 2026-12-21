# sharing/services.py
from decimal import Decimal, ROUND_HALF_UP
from types import SimpleNamespace
from core.domain.exceptions import ConflictError, AccessDeniedError
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from subscriptions.models import Subscription, SubscriptionMember
from .strategies import STRATEGY_MAP
from notifications.services import NotificationService


MIN_MEMBERS = 2
MAX_MEMBERS = 10


class SharingService:
    @staticmethod
    def _get_active_members(subscription):
        return list(
            subscription.members.filter(
                status__in=[
                    SubscriptionMember.Status.ACTIVE,
                    SubscriptionMember.Status.PENDING,
                ]
            )
        )

    @staticmethod
    def get_user_share(
            subscription,
            user_id: int,
            amount: Decimal,
    ) -> Decimal:
        """Возвращает личную стоимость подписки без изменения БД."""
        amount = Decimal(amount)

        if not subscription.is_shared:
            if subscription.owner_id != user_id:
                raise AccessDeniedError("Нет доступа к подписке.")
            return amount

        members = list(subscription.calc_members)

        if not any(
                m.user_id != subscription.owner_id
                for m in members
        ):
            if user_id != subscription.owner_id:
                raise AccessDeniedError("Нет доступа к подписке.")
            return amount

        owner = next(
            (m for m in members if m.user_id == subscription.owner_id),
            None,
        )

        member = next(
            (m for m in members if m.user_id == user_id),
            None,
        )

        if member is None:
            raise AccessDeniedError("Нет доступа к подписке.")

        if owner is None:
            raise ConflictError("В общей подписке отсутствует владелец.")

        # Владелец первым, чтобы остаток округления относился на него.
        members = [
            owner,
            *(m for m in members if m.id != owner.id),
        ]

        method = {
            Subscription.SplitType.EQUAL: "equal",
            Subscription.SplitType.PERCENT: "percent",
            Subscription.SplitType.EXACT: "exact",
            Subscription.SplitType.WEIGHT: "weight",
        }.get(subscription.split_type, subscription.split_type)

        if method not in STRATEGY_MAP:
            raise ConflictError("Неизвестный способ деления стоимости.")

        if method == "percent":
            percentages = [
                Decimal(m.share_percent or 0)
                for m in members
            ]

            if any(p < 0 for p in percentages) or sum(percentages) > 100:
                raise ConflictError("Некорректные доли участников.")

        strategy = STRATEGY_MAP[method]()
        price = SimpleNamespace(cost=amount)

        if method == "exact":
            original_cost = Decimal(subscription.cost)
            shares = strategy.calculate(price, members)

            if (
                    original_cost <= 0
                    or any(s < 0 for s in shares.values())
                    or sum(shares.values()) > original_cost
            ):
                raise ConflictError("Некорректные доли участников.")

            shares = {
                member_id: (
                        share * amount / original_cost
                ).quantize(
                    Decimal("0.01"),
                    rounding=ROUND_HALF_UP,
                )
                for member_id, share in shares.items()
            }

            shares[owner.id] += amount - sum(shares.values())

        else:
            if method == "weight":
                try:
                    strategy.validate(price, members)
                except ValidationError as exc:
                    raise ConflictError(
                        "Некорректные доли участников."
                    ) from exc

            shares = strategy.calculate(price, members)

        return shares[member.id]

    @staticmethod
    @transaction.atomic
    def make_shared(subscription: Subscription) -> Subscription:
        if subscription.is_shared:
            raise ValidationError("Подписка уже является общей.")
        subscription.is_shared = True
        subscription.split_type = Subscription.SplitType.EQUAL
        subscription.save(update_fields=["is_shared", "split_type"])

        SubscriptionMember.objects.get_or_create(
            subscription=subscription,
            user=subscription.owner,
            defaults={
                "role": SubscriptionMember.Role.OWNER,
                "status": SubscriptionMember.Status.ACTIVE,
                "joined_at": timezone.now(),
            },
        )
        return subscription

    @staticmethod
    @transaction.atomic
    def invite(subscription: Subscription, user) -> SubscriptionMember:
        if not subscription.is_shared:
            raise ValidationError("Подписка не является общей.")
        if user == subscription.owner:
            raise ValidationError("Владелец уже участвует.")

        active_count = subscription.members.filter(
            status__in=[
                SubscriptionMember.Status.ACTIVE,
                SubscriptionMember.Status.PENDING,
            ]
        ).count()
        if active_count >= MAX_MEMBERS:
            raise ValidationError(f"Нельзя превышать {MAX_MEMBERS} участников.")

        if subscription.members.filter(user=user).exists():
            raise ValidationError("Пользователь уже приглашён или участвует.")

        member = SubscriptionMember.objects.create(
            subscription=subscription,
            user=user,
            role=SubscriptionMember.Role.MEMBER,
            status=SubscriptionMember.Status.PENDING,
        )
        NotificationService.send_invite(member)
        return member

    @staticmethod
    @transaction.atomic
    def accept(member: SubscriptionMember) -> SubscriptionMember:
        if member.status != SubscriptionMember.Status.PENDING:
            raise ValidationError("Приглашение не в статусе pending.")
        member.status = SubscriptionMember.Status.ACTIVE
        member.joined_at = timezone.now()
        member.save(update_fields=["status", "joined_at"])

        # Пересчёт долей по текущей стратегии
        SharingService._recalculate(member.subscription)
        NotificationService.send_accepted(member)
        return member

    @staticmethod
    @transaction.atomic
    def decline(member: SubscriptionMember) -> SubscriptionMember:
        if member.status != SubscriptionMember.Status.PENDING:
            raise ValidationError("Приглашение не в статусе pending.")
        member.status = SubscriptionMember.Status.DECLINED
        member.save(update_fields=["status"])
        NotificationService.send_declined(member)
        return member

    @staticmethod
    @transaction.atomic
    def set_split(subscription: Subscription, split_type: str, member_shares: dict):
        if not subscription.is_shared:
            raise ValidationError("Подписка не является общей.")

        if split_type not in STRATEGY_MAP:
            raise ValidationError("Неизвестный способ деления.")

        members = SharingService._get_active_members(subscription)
        if len(members) < MIN_MEMBERS:
            raise ValidationError(f"Минимум {MIN_MEMBERS} участника.")

        for m in members:
            data = member_shares.get(m.id, {})
            if "share_amount" in data:
                m.share_amount = Decimal(str(data["share_amount"]))
            if "share_percent" in data:
                m.share_percent = Decimal(str(data["share_percent"]))
            m.save()

        subscription.split_type = split_type
        subscription.save(update_fields=["split_type"])

        strategy_cls = STRATEGY_MAP[split_type]
        strategy = strategy_cls()
        strategy.validate(subscription, members)
        shares = strategy.calculate(subscription, members)

        for m in members:
            if split_type == Subscription.SplitType.EQUAL:
                m.share_amount = shares[m.id]
                m.share_percent = None
                m.save(update_fields=["share_amount", "share_percent"])

        return shares

    @staticmethod
    @transaction.atomic
    def remove_member(member: SubscriptionMember, by_user):
        subscription = member.subscription
        if by_user != subscription.owner:
            raise ValidationError("Удалять участников может только владелец.")
        if member.role == SubscriptionMember.Role.OWNER:
            raise ValidationError("Нельзя удалить владельца.")

        member.status = SubscriptionMember.Status.LEFT
        member.save(update_fields=["status"])
        SharingService._recalculate(subscription)
        NotificationService.send_member_removed(member)

    @staticmethod
    @transaction.atomic
    def leave(member: SubscriptionMember):
        if member.role == SubscriptionMember.Role.OWNER:
            raise ValidationError("Владелец не может выйти. Передайте владение.")
        member.status = SubscriptionMember.Status.LEFT
        member.save(update_fields=["status"])
        SharingService._recalculate(member.subscription)
        NotificationService.send_left(member)

    @staticmethod
    def _recalculate(subscription: Subscription):
        members = SharingService._get_active_members(subscription)
        if len(members) < MIN_MEMBERS:
            subscription.is_shared = False
            subscription.split_type = Subscription.SplitType.NONE
            subscription.save(update_fields=["is_shared", "split_type"])
            return

        split_type = subscription.split_type
        if split_type in (Subscription.SplitType.NONE, ""):
            split_type = Subscription.SplitType.EQUAL
            subscription.split_type = split_type
            subscription.save(update_fields=["split_type"])

        strategy = STRATEGY_MAP[split_type]()
        strategy.validate(subscription, members)
        shares = strategy.calculate(subscription, members)

        for m in members:
            if split_type == Subscription.SplitType.EQUAL:
                m.share_amount = shares[m.id]
                m.save(update_fields=["share_amount"])