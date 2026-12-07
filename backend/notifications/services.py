from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from .models import Notification, NotificationPreference


class NotificationService:

    @staticmethod
    def _get_user_and_email(member):
        user = getattr(member, 'user', member)
        email = getattr(member, 'email', getattr(user, 'email', None))
        return user, email

    @staticmethod
    def send_notification(member, notif_type, subject, message):
        user, email = NotificationService._get_user_and_email(member)

        if not email:
            return False, "Email не найден"

        pref, _ = NotificationPreference.objects.get_or_create(user=user)
        if not pref.reminders_enabled:
            return False, "Уведомления отключены пользователем"

        notif, created = Notification.objects.get_or_create(
            user=user,
            type=notif_type,
            period_key=timezone.now().strftime('%Y-%m-%d'),  # Пример ключа для ежедневных
            defaults={
                'due_at': timezone.now(),
                'message': message,
                'status': Notification.Status.PENDING
            }
        )

        if not created and notif.status == Notification.Status.SENT:
            return True, "Уже отправлено"

        try:
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=False,
            )
            notif.status = Notification.Status.SENT
            notif.last_error = None
            notif.save()
            return True, "Отправлено"
        except Exception as e:
            notif.status = Notification.Status.FAILED
            notif.attempts += 1
            notif.last_error = str(e)
            notif.save()
            return False, str(e)

    @staticmethod
    def send_invite(member):
        return NotificationService.send_notification(
            member,
            Notification.Type.INVITE,
            "Вас пригласили",
            "Вы получили приглашение присоединиться."
        )

    @staticmethod
    def send_accepted(member):
        return NotificationService.send_notification(
            member,
            Notification.Type.ACCEPTED,
            "Приглашение принято",
            "Ваше приглашение было принято."
        )

    @staticmethod
    def send_declined(member):
        return NotificationService.send_notification(
            member,
            Notification.Type.DECLINED,
            "Приглашение отклонено",
            "Ваше приглашение было отклонено."
        )

    @staticmethod
    def send_member_removed(member):
        return NotificationService.send_notification(
            member,
            Notification.Type.REMOVED,
            "Участник удален",
            "Участник был удален из группы."
        )

    @staticmethod
    def send_left(member):
        return NotificationService.send_notification(
            member,
            Notification.Type.LEFT,
            "Участник вышел",
            "Участник покинул группу."
        )