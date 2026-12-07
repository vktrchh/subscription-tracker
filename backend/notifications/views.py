from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages
from .models import NotificationPreference


@login_required
@require_POST
def toggle_reminders(request):
    pref, created = NotificationPreference.objects.get_or_create(user=request.user)

    pref.reminders_enabled = not pref.reminders_enabled
    pref.save()

    status_text = "включены" if pref.reminders_enabled else "выключены"
    messages.success(request, f"Напоминания успешно {status_text}.")

    return redirect(request.META.get('HTTP_REFERER', '/'))