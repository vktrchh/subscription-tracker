from datetime import date
from decimal import Decimal
from django.db.models import Sum, Q
from django.db.models.functions import Coalesce
from reports.models import ChargeEvent


class ExpenseReportService:
    @staticmethod
    def get_expenses_by_category(user, start_date: date, end_date: date) -> list[dict]:

        qs = ChargeEvent.objects.filter(
            user=user,
            charged_at__date__gte=start_date,
            charged_at__date__lte=end_date,
        ).select_related("category")

        results = (
            qs.values("category", "category_name_snapshot", "currency")
            .annotate(total=Sum("amount"))
            .order_by("-total")
        )

        report = []
        for row in results:
            if row["category"]:
                cat_name = row["category_name_snapshot"]
            else:
                cat_name = row["category_name_snapshot"] or "Без категории"

            report.append({
                "category_id": row["category"],
                "category_name": cat_name,
                "total": row["total"],
                "currency": row["currency"],
            })

        return report