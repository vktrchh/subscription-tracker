from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP


@dataclass(frozen=True)
class Money:
    amount: Decimal
    currency: str

    def __post_init__(self):
        object.__setattr__(
            self, "amount",
            Decimal(self.amount).quantize(Decimal("0.000001")),
        )

    def add(self, other: "Money") -> "Money":
        if self.currency != other.currency:
            raise ValueError("Нельзя складывать суммы в разных валютах")
        return Money(self.amount + other.amount, self.currency)

    def multiply(self, k: Decimal) -> "Money":
        return Money(self.amount * Decimal(k), self.currency)

    def to_base(self, rate: Decimal, base_currency: str) -> "Money":
        return Money(self.amount * Decimal(rate), base_currency)

    def round_for_user(self) -> Decimal:
        # F_Calc_2: округление один раз — при выдаче
        return self.amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)