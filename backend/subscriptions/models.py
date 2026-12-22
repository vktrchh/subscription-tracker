from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Category(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="categories",
        verbose_name="Владелец",
    )
    name = models.CharField("Название", max_length=30)

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        constraints = [
            models.UniqueConstraint(
                fields=["owner", "name"],
                name="uniq_category_owner_name",
            ),
        ]
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name

class ChargeEvent(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="charge_events",
    )
    subscription = models.ForeignKey(
        "subscriptions.Subscription",
        on_delete=models.CASCADE,
        related_name="charge_events",
    )
    charged_at = models.DateTimeField(
        "Дата списания",
        db_index=True,
    )
    amount = models.DecimalField(
        "Сумма",
        max_digits=12,
        decimal_places=2,
    )
    currency = models.CharField(max_length=3)

    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    category_name_snapshot = models.CharField(
        max_length=30,
        null=True,
        blank=True,
    )

    class Meta:
        verbose_name = "Событие списания"
        verbose_name_plural = "События списаний"
        ordering = ["-charged_at"]
        indexes = [
            models.Index(
                fields=["user", "charged_at"],
                name="idx_user_charge_date",
            ),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["subscription", "user", "charged_at"],
                name="uniq_charge_event_user_date",
            ),
        ]


class Subscription(models.Model):
    class Periodicity(models.TextChoices):
        WEEK = "неделя"
        MONTH = "месяц"
        QUARTER = "квартал"
        YEAR = "год"
        CUSTOM = "произвольный интервал"

    class Status(models.TextChoices):
        ACTIVE = "активна"
        PAUSED = "приостановлена"
        CANCELLED = "отменена"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="subscriptions",
        verbose_name="Владелец",
    )
    name = models.CharField("Название", max_length=60)
    cost = models.DecimalField(
        "Стоимость",
        max_digits=9,
        decimal_places=2,
        validators=[MinValueValidator(0.01), MaxValueValidator(1000000)],  # F_Sub_5
    )
    currency = models.CharField("Валюта", max_length=3)

    periodicity = models.CharField(
        "Периодичность", max_length=21, choices=Periodicity.choices
    )

    custom_interval_days = models.PositiveSmallIntegerField(
        "Интервал в днях",
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(365)]
    )

    next_charge_date = models.DateField("Дата следующего списания")  # F_Sub_7
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="subscriptions",
        verbose_name="Категория",
    )
    status = models.CharField(
        "Статус", max_length=14, choices=Status.choices, default=Status.ACTIVE
    )

    # F_Sub_8: Пробный период
    trial_ends_on = models.DateField("Окончание пробного периода", null=True, blank=True)
    cost_after_trial = models.DecimalField(
        "Стоимость после пробного периода",
        max_digits=9,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(1000000)]
    )

    # F_Sub_14: Отмена
    cancelled_on = models.DateField("Дата отмены", null=True, blank=True)

    # Системные поля
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Подписка"
        verbose_name_plural = "Подписки"
        indexes = [
            models.Index(fields=['owner', 'next_charge_date'], name='idx_owner_next_charge'),
        ]
        ordering = ["-created_at"]

    class SplitType(models.TextChoices):
        NONE = "Не делится"
        EQUAL = "Поровну"
        PERCENT = "По процентам"
        EXACT = "Точными суммами"
        WEIGHT = "По долям"

    is_shared = models.BooleanField("Общая", default=False)
    split_type = models.CharField(
        "Способ деления", max_length=15,
        choices=SplitType.choices, default=SplitType.NONE,
    )

    def __str__(self) -> str:
        return self.name


class AuditLog(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        db_index=True
    )
    operation = models.CharField(max_length=50, db_index=True)
    entity_id = models.IntegerField(db_index=True)
    entity_type = models.CharField(max_length=50, db_index=True)
    timestamp = models.DateTimeField()
    details = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name = "Запись аудита"
        verbose_name_plural = "Журнал аудита"
        ordering = ['-timestamp']

    def __str__(self) -> str:
        return f"{self.operation} {self.entity_type}#{self.entity_id} ({self.user})"



class SubscriptionMember(models.Model):
    class Role(models.TextChoices):
        OWNER = "Владелец"
        MEMBER = "Участник"

    class Status(models.TextChoices):
        PENDING = "Приглашён"
        ACTIVE = "Активен"
        DECLINED = "Отклонён"
        LEFT = "Вышел"

    subscription = models.ForeignKey(
        Subscription,
        on_delete=models.CASCADE,
        related_name="members",
        verbose_name="Подписка",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="shared_subscriptions",
        verbose_name="Участник",
    )
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.MEMBER)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)

    share_amount = models.DecimalField(
        "Доля (в валюте подписки)",
        max_digits=9, decimal_places=2, null=True, blank=True,
    )
    share_percent = models.DecimalField(
        "Доля (%)",
        max_digits=5, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )

    invited_at = models.DateTimeField(auto_now_add=True)
    joined_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Участник подписки"
        verbose_name_plural = "Участники подписок"
        constraints = [
            models.UniqueConstraint(
                fields=["subscription", "user"],
                name="uniq_subscription_member",
            ),
        ]
        indexes = [
            models.Index(fields=["user", "status"], name="idx_member_user_status"),
        ]

    def __str__(self):
        return f"{self.user} -> {self.subscription} ({self.status})"