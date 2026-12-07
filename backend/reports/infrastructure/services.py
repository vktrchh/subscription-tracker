from django.utils import timezone
from reports.models import ChargeEvent
from subscriptions.models import Subscription


def record_charge(subscription: Subscription, amount=None, charged_at=None):
    charged_at = charged_at or timezone.now()
    amount = amount if amount is not None else subscription.cost

    category_name = subscription.category.name if subscription.category else None

    return ChargeEvent.objects.create(
        user=subscription.owner,
        subscription=subscription,
        charged_at=charged_at,
        amount=amount,
        currency=subscription.currency,
        category=subscription.category,
        category_name_snapshot=category_name,
    )