from datetime import date
from django.db.models import Sum
from django.db.models.functions import TruncMonth

from reports.models import ChargeEvent


class ExpenseReportService:

    @staticmethod
    def get_monthly_dynamics(user, start_date: date, end_date: date) -> list[dict]:
        qs = ChargeEvent.objects.filter(
            user=user,
            charged_at__date__gte=start_date,
            charged_at__date__lte=end_date,
        )

        rows = (
            qs.annotate(month=TruncMonth("charged_at"))
              .values("month", "currency")
              .annotate(total=Sum("amount"))
              .order_by("month", "currency")
        )

        return [
            {
                "month": r["month"].strftime("%Y-%m"),
                "total": format(r["total"], ".2f"),
                "currency": r["currency"],
            }
            for r in rows
        ]