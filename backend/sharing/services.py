# sharing/services.py
from decimal import Decimal, InvalidOperation, ROUND_DOWN
from types import SimpleNamespace
from core.domain.exceptions import (
    ConflictError,
    AccessDeniedError,
    NotFoundError,
)
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from subscriptions.models import Subscription, SubscriptionMember
from .strategies import STRATEGY_MAP
from notifications.services import NotificationService


MIN_MEMBERS = 2
MAX_MEMBERS = 10

SPLIT_TYPES = {
    "equal": Subscription.SplitType.EQUAL,
    "percent": Subscription.SplitType.PERCENT,
    "exact": Subscription.SplitType.EXACT,
    "weight": Subscription.SplitType.WEIGHT,
}


def normalize_split_type(value):
    aliases = {
        stored: key for key, stored in SPLIT_TYPES.items()
    }
    aliases["shares"] = "weight"

    return aliases.get(value, value)


class SharingService:
    @staticmethod
    def get_member(subscription_id, user_id):
        member = SubscriptionMember.objects.filter(
            subscription_id=subscription_id,
            user_id=user_id,
            subscription__is_shared=True,
        ).first()

        if member is None:
            raise NotFoundError("Участник не найден.")

        return member

    @staticmethod
    def get_invitation(invitation_id, user_id):
        member = SubscriptionMember.objects.filter(
            pk=invitation_id,
            user_id=user_id,
            role=SubscriptionMember.Role.MEMBER,
        ).first()

        if member is None:
            raise NotFoundError("Приглашение не найдено.")

        return member

    @staticmethod
    def _display_name(user, current_user_id):
        if user.pk == current_user_id:
            return "Вы"

        return user.get_full_name() or user.get_username().split("@")[0]

    @staticmethod
    def _period_label(subscription):
        labels = {
            Subscription.Periodicity.WEEK: "раз в неделю",
            Subscription.Periodicity.MONTH: "раз в месяц",
            Subscription.Periodicity.QUARTER: "раз в квартал",
            Subscription.Periodicity.YEAR: "раз в год",
        }

        if subscription.periodicity == Subscription.Periodicity.CUSTOM:
            return f"каждые {subscription.custom_interval_days} дн."

        return labels.get(
            subscription.periodicity,
            subscription.periodicity,
        )

    @staticmethod
    def list_shared(user):
        from subscriptions.services import get_subscription_service

        all_subscriptions = get_subscription_service().list_for_calc(
            user_id=user.pk,
        )

        subscriptions = [
            sub for sub in all_subscriptions
            if sub.is_shared
        ]

        owned_ids = [
            sub.pk for sub in subscriptions
            if sub.owner_id == user.pk
        ]

        additional_members = {}

        for member in SubscriptionMember.objects.filter(
            subscription_id__in=owned_ids,
            status__in=[
                SubscriptionMember.Status.PENDING,
                SubscriptionMember.Status.DECLINED,
            ],
        ).select_related("user"):
            additional_members.setdefault(
                member.subscription_id, []
            ).append(member)

        status_map = {
            SubscriptionMember.Status.ACTIVE: "accepted",
            SubscriptionMember.Status.PENDING: "pending",
            SubscriptionMember.Status.DECLINED: "declined",
        }

        result = []

        for sub in subscriptions:
            is_owner = sub.owner_id == user.pk
            method = normalize_split_type(sub.split_type)

            members = list(sub.calc_members)
            members += additional_members.get(sub.pk, [])

            member_data = []

            for member in members:
                active = (
                    member.status == SubscriptionMember.Status.ACTIVE
                )

                share = None
                split_value = None

                if active:
                    share = SharingService.get_user_share(
                        sub, member.user_id, sub.cost
                    )

                    if method == "percent":
                        split_value = f"{member.share_percent or 0:.2f}"
                    elif method == "exact":
                        split_value = f"{member.share_amount or 0:.2f}"
                    elif method == "weight":
                        split_value = f"{member.share_amount or 1:.0f}"

                member_data.append({
                    "userId": member.user_id,
                    "name": SharingService._display_name(
                        member.user, user.pk
                    ),
                    "email": (
                        member.user.email
                        if is_owner or member.user_id == user.pk
                        else ""
                    ),
                    "isOwner": member.user_id == sub.owner_id,
                    "status": status_map[member.status],
                    "splitValue": split_value,
                    "share": f"{share:.2f}" if share is not None else None,
                })

            result.append({
                "id": sub.pk,
                "name": sub.name,
                "category": (
                    sub.category.name if sub.category else "Без категории"
                ),
                "price": f"{sub.cost:.2f}",
                "currency": sub.currency,
                "periodLabel": SharingService._period_label(sub),
                "role": "owner" if is_owner else "member",
                "ownerName": SharingService._display_name(
                    sub.owner, user.pk
                ),
                "splitMethod": "shares" if method == "weight" else method,
                "members": member_data,
            })

        invitations = SubscriptionMember.objects.filter(
            user_id=user.pk,
            status=SubscriptionMember.Status.PENDING,
            subscription__is_shared=True,
        ).select_related("subscription__owner")

        return {
            "currentUserId": user.pk,
            "subscriptions": result,
            "availableSubscriptions": [
                {
                    "id": sub.pk,
                    "name": sub.name,
                    "category": (
                        sub.category.name if sub.category else "Без категории"
                    ),
                    "price": f"{sub.cost:.2f}",
                    "currency": sub.currency,
                    "periodLabel": SharingService._period_label(sub),
                }
                for sub in all_subscriptions
                if not sub.is_shared and sub.owner_id == user.pk
            ],
            "invitations": [
                {
                    "id": member.pk,
                    "subscriptionName": member.subscription.name,
                    "ownerName": SharingService._display_name(
                        member.subscription.owner, user.pk
                    ),
                    "price": f"{member.subscription.cost:.2f}",
                    "currency": member.subscription.currency,
                    "periodLabel": SharingService._period_label(
                        member.subscription
                    ),
                }
                for member in invitations
            ],
        }

    @staticmethod
    def _get_active_members(subscription):
        return list(
            subscription.members.filter(
                status=SubscriptionMember.Status.ACTIVE
            ).order_by("id")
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

        method = normalize_split_type(subscription.split_type)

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
    def make_shared(subscription: Subscription, by_user):
        subscription = Subscription.objects.select_for_update().get(
            pk=subscription.pk
        )

        SharingService._require_owner(subscription, by_user)

        if subscription.is_shared:
            raise ValidationError("Подписка уже является общей.")

        subscription.is_shared = True
        subscription.split_type = Subscription.SplitType.EQUAL
        subscription.save(update_fields=["is_shared", "split_type"])

        SubscriptionMember.objects.update_or_create(
            subscription=subscription,
            user=subscription.owner,
            defaults={
                "role": SubscriptionMember.Role.OWNER,
                "status": SubscriptionMember.Status.ACTIVE,
                "joined_at": timezone.now(),
                "share_amount": subscription.cost,
                "share_percent": None,
            },
        )

        return subscription

    @staticmethod
    @transaction.atomic
    def invite(subscription: Subscription, user, by_user):
        subscription = Subscription.objects.select_for_update().get(
            pk=subscription.pk
        )

        SharingService._require_owner(subscription, by_user)

        if not subscription.is_shared:
            raise ValidationError("Подписка не является общей.")

        if user is None or not user.is_active:
            raise ValidationError("Пользователь не найден")

        if user.pk == subscription.owner_id:
            raise ValidationError("Владелец уже участвует.")

        occupied_statuses = [
            SubscriptionMember.Status.ACTIVE,
            SubscriptionMember.Status.PENDING,
        ]

        member = subscription.members.filter(user=user).first()

        if member and member.status in occupied_statuses:
            raise ValidationError(
                "Пользователь уже приглашён или участвует."
            )

        count = subscription.members.filter(
            status__in=occupied_statuses
        ).count()

        if count >= MAX_MEMBERS:
            raise ValidationError(
                f"Максимальное количество участников — {MAX_MEMBERS}."
            )

        if member is None:
            member = SubscriptionMember.objects.create(
                subscription=subscription,
                user=user,
                role=SubscriptionMember.Role.MEMBER,
                status=SubscriptionMember.Status.PENDING,
            )
        else:
            member.status = SubscriptionMember.Status.PENDING
            member.invited_at = timezone.now()
            member.joined_at = None
            member.share_amount = None
            member.share_percent = None
            member.save()

        NotificationService.send_invite(member)

        return member

    @staticmethod
    @transaction.atomic
    def accept(member: SubscriptionMember, by_user):
        member = SharingService._lock_member(member)

        if member.user_id != by_user.pk:
            raise AccessDeniedError("Нет доступа к приглашению.")

        if not member.subscription.is_shared:
            raise ValidationError("Подписка не является общей.")

        if member.status != SubscriptionMember.Status.PENDING:
            raise ValidationError("Приглашение уже обработано.")

        member.status = SubscriptionMember.Status.ACTIVE
        member.joined_at = timezone.now()
        member.save(update_fields=["status", "joined_at"])

        SharingService._recalculate(member.subscription)
        member.refresh_from_db()

        NotificationService.send_accepted(member)

        return member

    @staticmethod
    @transaction.atomic
    def decline(member: SubscriptionMember, by_user):
        member = SharingService._lock_member(member)

        if member.user_id != by_user.pk:
            raise AccessDeniedError("Нет доступа к приглашению.")

        if member.status != SubscriptionMember.Status.PENDING:
            raise ValidationError("Приглашение уже обработано.")

        member.status = SubscriptionMember.Status.DECLINED
        member.save(update_fields=["status"])

        NotificationService.send_declined(member)

        return member

    @staticmethod
    @transaction.atomic
    def set_split(
            subscription: Subscription,
            split_type: str,
            member_shares: dict,
            by_user,
    ):
        subscription = Subscription.objects.select_for_update().get(
            pk=subscription.pk
        )

        if subscription.owner_id != by_user.pk:
            raise AccessDeniedError(
                "Изменять способ деления может только владелец."
            )

        if not subscription.is_shared:
            raise ValidationError("Подписка не является общей.")

        method = normalize_split_type(split_type)

        if method not in STRATEGY_MAP:
            raise ValidationError("Неизвестный способ деления.")

        members = SharingService._get_active_members(subscription)

        if len(members) < MIN_MEMBERS:
            raise ValidationError(
                f"Минимум {MIN_MEMBERS} участника."
            )

        if method != "equal":
            values = {
                str(key): value
                for key, value in member_shares.items()
            }

            expected = {str(m.user_id) for m in members}

            if set(values) != expected:
                raise ValidationError(
                    "Укажите доли всех активных участников."
                )

            for member in members:
                try:
                    value = Decimal(
                        str(values[str(member.user_id)]).replace(",", ".")
                    )
                except (InvalidOperation, ValueError):
                    raise ValidationError("Некорректное значение доли.")

                if (
                        not value.is_finite()
                        or value < 0
                        or value > Decimal("9999999.99")
                        or value.as_tuple().exponent < -2
                ):
                    raise ValidationError("Некорректное значение доли.")

                if method == "percent":
                    member.share_percent = value

                elif method == "weight":
                    if (
                            value <= 0
                            or value > 999999
                            or value != value.to_integral_value()
                    ):
                        raise ValidationError(
                            "Вес должен быть положительным целым числом."
                        )

                    member.share_amount = value

                elif method == "exact":
                    member.share_amount = value

        strategy = STRATEGY_MAP[method]()
        strategy.validate(subscription, members)
        shares = strategy.calculate(subscription, members)

        subscription.split_type = SPLIT_TYPES[method]
        subscription.save(update_fields=["split_type"])

        SharingService._save_shares(members, method, shares)

        return shares

    @staticmethod
    @transaction.atomic
    def remove_member(member: SubscriptionMember, by_user):
        member = SharingService._lock_member(member)
        subscription = member.subscription

        SharingService._require_owner(subscription, by_user)

        if member.role == SubscriptionMember.Role.OWNER:
            raise ValidationError("Нельзя исключить владельца.")

        if member.status not in (
                SubscriptionMember.Status.ACTIVE,
                SubscriptionMember.Status.PENDING,
        ):
            raise ValidationError("Пользователь не участвует в подписке.")

        was_active = member.status == SubscriptionMember.Status.ACTIVE

        member.status = SubscriptionMember.Status.LEFT
        member.save(update_fields=["status"])

        if was_active:
            SharingService._recalculate(subscription)

        NotificationService.send_member_removed(member)

    @staticmethod
    @transaction.atomic
    def leave(member: SubscriptionMember, by_user):
        member = SharingService._lock_member(member)

        if member.user_id != by_user.pk:
            raise AccessDeniedError("Нет доступа к подписке.")

        if member.role == SubscriptionMember.Role.OWNER:
            raise ValidationError("Владелец не может выйти из подписки.")

        if member.status != SubscriptionMember.Status.ACTIVE:
            raise ValidationError("Вы не участвуете в подписке.")

        member.status = SubscriptionMember.Status.LEFT
        member.save(update_fields=["status"])

        shares = SharingService._recalculate(member.subscription)

        remaining = [
            (m.user, shares[m.id])
            for m in SharingService._get_active_members(member.subscription)
        ]

        NotificationService.notify_member_left(member, remaining)
    @staticmethod
    def _recalculate(subscription: Subscription):
        members = SharingService._get_active_members(subscription)

        owner = next(
            (
                m for m in members
                if m.user_id == subscription.owner_id
            ),
            None,
        )

        if owner is None:
            raise ConflictError(
                "В общей подписке отсутствует владелец."
            )

        method = normalize_split_type(subscription.split_type)

        if method not in STRATEGY_MAP:
            raise ConflictError("Неизвестный способ деления.")

        if method == "weight":
            for member in members:
                if not member.share_amount:
                    member.share_amount = Decimal("1")

        elif method == "percent":
            total_percent = sum(
                Decimal(m.share_percent or 0)
                for m in members
            )

            for member in members:
                percent = Decimal(member.share_percent or 0)

                if total_percent > 0:
                    member.share_percent = (
                            percent * Decimal("100") / total_percent
                    ).quantize(
                        Decimal("0.01"),
                        rounding=ROUND_DOWN,
                    )
                else:
                    member.share_percent = Decimal("0")

            owner.share_percent += Decimal("100") - sum(
                m.share_percent for m in members
            )

        elif method == "exact":
            other_total = Decimal("0")

            for member in members:
                if member.id != owner.id:
                    member.share_amount = Decimal(
                        member.share_amount or 0
                    )
                    other_total += member.share_amount

            owner.share_amount = subscription.cost - other_total

        strategy = STRATEGY_MAP[method]()
        strategy.validate(subscription, members)

        shares = strategy.calculate(subscription, members)

        subscription.split_type = SPLIT_TYPES[method]
        subscription.save(update_fields=["split_type"])

        SharingService._save_shares(members, method, shares)

        return shares

    @staticmethod
    def _save_shares(members, method, shares):
        for member in members:
            if method in ("equal", "percent"):
                member.share_amount = shares[member.id]

            if method != "percent":
                member.share_percent = None

            member.save(
                update_fields=["share_amount", "share_percent"]
            )

    @staticmethod
    def _lock_member(member):
        subscription = Subscription.objects.select_for_update().get(
            pk=member.subscription_id
        )

        member = SubscriptionMember.objects.select_for_update().get(
            pk=member.pk,
            subscription_id=subscription.pk,
        )

        member.subscription = subscription

        return member

    @staticmethod
    def _require_owner(subscription, user):
        if subscription.owner_id != user.pk:
            raise AccessDeniedError(
                "Действие доступно только владельцу подписки."
            )