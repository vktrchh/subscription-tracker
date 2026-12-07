from datetime import datetime
from dateutil.relativedelta import relativedelta
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from reports.application.reports_service import ExpenseReportService


class MonthlyDynamicsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        start_str = request.query_params.get("start")
        end_str = request.query_params.get("end")
        if not start_str or not end_str:
            return Response(
                {"detail": "Укажите 'start' и 'end' (YYYY-MM-DD)."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            start = datetime.strptime(start_str, "%Y-%m-%d").date()
            end = datetime.strptime(end_str, "%Y-%m-%d").date()
        except ValueError:
            return Response(
                {"detail": "Неверный формат даты."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if start > end:
            return Response(
                {"detail": "start позже end."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        delta = relativedelta(end, start)
        months = delta.years * 12 + delta.months + 1
        if months > 12:
            return Response(
                {"detail": "Период не должен превышать 12 месяцев."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        dynamics = ExpenseReportService.get_monthly_dynamics(
            user=request.user, start_date=start, end_date=end,
        )
        return Response({
            "period": {"start": start, "end": end, "months": months},
            "dynamics": dynamics,
        })