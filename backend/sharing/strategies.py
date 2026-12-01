from abc import ABC, abstractmethod
from decimal import Decimal, ROUND_HALF_UP
from django.core.exceptions import ValidationError

CENT = Decimal("0.01")


class SplitStrategy(ABC):

    @abstractmethod
    def validate(self, subscription, members) -> None:...

    @abstractmethod
    def calculate(self, subscription, members) -> dict:...


def _quantize(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


class EqualSplitStrategy(SplitStrategy):

    def validate(self, subscription, members):
        if not members:
            raise ValidationError("Нет участников для деления.")

    def calculate(self, subscription, members):
        total = Decimal(subscription.cost)
        n = len(members)
        base = _quantize(total / n)
        shares = {m.id: base for m in members}

        owner = next((m for m in members if m.role == "owner"), members[0])
        remainder = total - base * n
        shares[owner.id] = _quantize(shares[owner.id] + remainder)
        return shares


class PercentSplitStrategy(SplitStrategy):

    def validate(self, subscription, members):
        total_percent = sum(Decimal(str(m.share_percent or 0)) for m in members)
        if total_percent != Decimal("100"):
            raise ValidationError(
                f"Сумма процентов должна быть 100, сейчас {total_percent}."
            )

    def calculate(self, subscription, members):
        total = Decimal(subscription.cost)
        shares = {}
        for m in members:
            percent = Decimal(str(m.share_percent or 0))
            shares[m.id] = _quantize(total * percent / Decimal("100"))

        diff = total - sum(shares.values())
        if diff != 0:
            owner = next((m for m in members if m.role == "owner"), members[0])
            shares[owner.id] = _quantize(shares[owner.id] + diff)
        return shares


class ExactAmountSplitStrategy(SplitStrategy):

    def validate(self, subscription, members):
        total = sum(Decimal(str(m.share_amount or 0)) for m in members)
        if total != Decimal(subscription.cost):
            raise ValidationError(
                f"Сумма долей ({total}) должна равняться стоимости подписки "
                f"({subscription.cost})."
            )

    def calculate(self, subscription, members):
        return {m.id: _quantize(Decimal(str(m.share_amount or 0))) for m in members}


class CustomShareSplitStrategy(SplitStrategy):

    def validate(self, subscription, members):
        weights = [Decimal(str(m.share_amount or 0)) for m in members]
        if any(w <= 0 for w in weights):
            raise ValidationError("Все веса должны быть больше нуля.")
        if sum(weights) <= 0:
            raise ValidationError("Сумма весов должна быть больше нуля.")

    def calculate(self, subscription, members):
        total = Decimal(subscription.cost)
        weight_sum = sum(Decimal(str(m.share_amount or 0)) for m in members)
        shares = {}
        for m in members:
            weight = Decimal(str(m.share_amount or 0))
            shares[m.id] = _quantize(total * weight / weight_sum)

        diff = total - sum(shares.values())
        if diff != 0:
            owner = next((m for m in members if m.role == "owner"), members[0])
            shares[owner.id] = _quantize(shares[owner.id] + diff)
        return shares


STRATEGY_MAP = {
    "equal": EqualSplitStrategy,
    "percent": PercentSplitStrategy,
    "exact": ExactAmountSplitStrategy,
    "weight": CustomShareSplitStrategy,
}