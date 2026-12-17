from django.db import models
from django.conf import settings
from django.utils import timezone

class Reminder(models.Model):
    subscription = models.ForeignKey("subscriptions.Subscription", on_delete=models.CASCADE)
    period_key = models.CharField(max_length=128)
    scheduled_for = models.DateTimeField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["subscription", "period_key"],
                name="uniq_reminder_period",
            )
        ]


class Notification(models.Model):
    class Status(models.TextChoices):
        PENDING = 'Ожидает'
        SENT = 'Отправлено'
        FAILED = 'Ошибка'
        SKIPPED = "Пропущено"

    class Type(models.TextChoices):
        CHARGE_REMINDER = "Напоминание о списании"
        TRIAL_END_REMINDER = "Напоминание об окончании trial"
        INVITE = "Приглашение"
        ACCEPTED = "Принято"
        DECLINED = "Отклонено"
        MEMBER_LEFT = "Участник вышел"
        MEMBER_REMOVED = "Участник удалён"
        COST_CHANGED = "Изменение стоимости"

    MAX_ATTEMPTS = 3
    RETRY_INTERVAL = timezone.timedelta(minutes=15)

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name='Получатель'
    )
    subscription = models.ForeignKey(
        "subscriptions.Subscription",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="notifications",
        verbose_name="Подписка",
    )

    type = models.CharField(max_length=30, choices=Type.choices, verbose_name='Тип')

    period_key = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        db_index=True,
        verbose_name='Ключ строка'
    )

    due_at = models.DateTimeField(verbose_name='Время отправки')

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING
    )
    attempts = models.PositiveIntegerField(default=0)
    max_attempts = models.PositiveIntegerField(default=3)
    next_attempt_at = models.DateTimeField(null=True, blank=True, db_index=True)
    last_error = models.TextField(blank=True, null=True)
    message = models.TextField(blank=True)

    sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Уведомление'
        verbose_name_plural = 'Уведомления'
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'type', 'period_key'],
                name='unique_notification_per_period',
                condition=models.Q(period_key__isnull=False)
            )
        ]

    def __str__(self):
        return f"{self.get_type_display()} для {self.user} ({self.status})"

    @property
    def can_retry(self) -> bool:
        return (
            self.status == self.Status.FAILED
            and self.attempts < self.max_attempts
        )

    @property
    def is_exhausted(self) -> bool:
        return (
            self.status == self.Status.FAILED
            and self.attempts >= self.max_attempts
        )


class NotificationPreference(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notification_preference",
    )
    reminders_enabled = models.BooleanField("Напоминания включены", default=True)

    def __str__(self) -> str:
        return f"{self.user}: {'on' if self.reminders_enabled else 'off'}"
