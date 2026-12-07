from django.db import models
from django.conf import settings


class Notification(models.Model):
    class Status(models.TextChoices):
        PENDING = 'Ожидает'
        SENT = 'Отправлено'
        FAILED = 'Ошибка'

    class Type(models.TextChoices):
        INVITE = 'Приглашение'
        ACCEPTED = 'Принято'
        DECLINED = 'Отклонено'
        REMOVED = 'Удален'
        LEFT = 'Вышел'
        REMINDER = 'Напоминание'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name='Получатель'
    )

    type = models.CharField(max_length=20, choices=Type.choices, verbose_name='Тип')
    period_key = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        db_index=True,
        verbose_name='Ключ периода',
        help_text='Например: 2025-01-01 для ежедневных напоминаний'
    )
    due_at = models.DateTimeField(verbose_name='Время отправки')
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name='Статус'
    )
    attempts = models.PositiveIntegerField(default=0, verbose_name='Попытки')
    last_error = models.TextField(blank=True, null=True, verbose_name='Последняя ошибка')

    message = models.TextField(blank=True, verbose_name='Сообщение')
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


class NotificationPreference(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notification_preference'
    )
    reminders_enabled = models.BooleanField(
        default=True,
        verbose_name='Напоминания включены'
    )

    def __str__(self):
        return f"Настройки {self.user}: {'вкл' if self.reminders_enabled else 'выкл'}"
