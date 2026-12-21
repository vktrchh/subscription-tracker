from datetime import date
from decimal import Decimal
from zoneinfo import ZoneInfo

from subscriptions.services import list_charge_events


class ExpenseReportService:

    @staticmethod
    def get_monthly_dynamics(
        user,
        start_date: date,
        end_date: date,
    ) -> list[dict]:

        events = list_charge_events(
            user.id,
            start_date,
            end_date,
        )

        totals = {}

        for event in events:
            month = event["charged_at"].astimezone(
                ZoneInfo("Europe/Moscow")
            ).strftime("%Y-%m")

            key = (month, event["currency"])

            totals[key] = (
                totals.get(key, Decimal("0.00"))
                + event["amount"]
            )

        return [
            {
                "month": month,
                "total": format(total, ".2f"),
                "currency": currency,
            }
            for (month, currency), total
            in sorted(totals.items())
        ]