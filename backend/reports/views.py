from datetime import datetime
from dateutil.relativedelta import relativedelta
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated

from reports.application.reports_service import ExpenseReportService


class MonthlyDynamicsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        start_str = request.query_params.get("start")
        end_str = request.query_params.get("end")
        if not start_str or not end_str:
            fields = {}

            if not start_str:
                fields["start"] = ["Обязательное поле."]

            if not end_str:
                fields["end"] = ["Обязательное поле."]

            raise ValidationError(fields)
        try:
            start = datetime.strptime(start_str, "%Y-%m-%d").date()
            end = datetime.strptime(end_str, "%Y-%m-%d").date()
        except ValueError:
            raise ValidationError("Неверный формат даты. Используйте YYYY-MM-DD.")
        if start > end:
            raise ValidationError({
                "end": ["Дата окончания не может быть раньше даты начала."]
            })

        delta = relativedelta(end, start)
        months = delta.years * 12 + delta.months + 1
        if months > 12:
            raise ValidationError({
                "end": ["Период не должен превышать 12 месяцев."]
            })

        dynamics = ExpenseReportService.get_monthly_dynamics(
            user=request.user, start_date=start, end_date=end,
        )
        return Response({
            "period": {"start": start, "end": end, "months": months},
            "dynamics": dynamics,
        })