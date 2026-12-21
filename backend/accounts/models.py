from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models

from core.domain.currencies import (
    DEFAULT_CURRENCY,
    SUPPORTED_CURRENCIES,
)


class UserSettings(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="settings",
    )

    base_currency = models.CharField(
        "Базовая валюта",
        max_length=3,
        choices=[
            (currency, currency)
            for currency in sorted(SUPPORTED_CURRENCIES)
        ],
        default=DEFAULT_CURRENCY,
    )

    monthly_limit = models.DecimalField(
        "Месячный лимит расходов",
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        default=None,
        validators=[
            MinValueValidator(Decimal("0.01")),
            MaxValueValidator(Decimal("999999999.99")),
        ],
    )

    class Meta:
        db_table = "user_settings"
        verbose_name = "Настройки пользователя"
        verbose_name_plural = "Настройки пользователей"

    def __str__(self):
        return f"Настройки пользователя {self.user_id}"