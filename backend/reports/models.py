from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator


class ChargeEvent(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="charge_events",
        verbose_name="Пользователь",
    )
    subscription = models.ForeignKey(
        "subscriptions.Subscription",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="charge_events",
        verbose_name="Подписка",
        help_text="Может быть NULL, если подписка была удалена",
    )

    charged_at = models.DateTimeField("Дата списания", db_index=True)
    amount = models.DecimalField(
        "Сумма",
        max_digits=9,
        decimal_places=2,
        validators=[MinValueValidator(0.01)]
    )
    currency = models.CharField("Валюта", max_length=3)
    category = models.ForeignKey(
        "subscriptions.Category",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Категория",
    )

    category_name_snapshot = models.CharField(
        "Название категории (снимок)",
        max_length=30,
        blank=True,
        null=True
    )

    class Meta:
        verbose_name = "Событие списания"
        verbose_name_plural = "События списаний"
        ordering = ["-charged_at"]
        indexes = [
            models.Index(fields=["user", "charged_at"], name="idx_user_charged_at"),
            models.Index(fields=["user", "category"], name="idx_user_category"),
        ]

    def __str__(self) -> str:
        return f"{self.amount} {self.currency} ({self.category_name_snapshot or 'Без категории'})"
