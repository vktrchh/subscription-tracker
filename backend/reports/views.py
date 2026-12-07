from datetime import datetime
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from reports.application.reports_service import ExpenseReportService


class ExpenseReportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        start_str = request.query_params.get("start")
        end_str = request.query_params.get("end")

        if not start_str or not end_str:
            return Response(
                {"detail": "Необходимо указать параметры 'start' и 'end' (YYYY-MM-DD)."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            start_date = datetime.strptime(start_str, "%Y-%m-%d").date()
            end_date = datetime.strptime(end_str, "%Y-%m-%d").date()
        except ValueError:
            return Response(
                {"detail": "Неверный формат даты. Используйте YYYY-MM-DD."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if start_date > end_date:
            return Response(
                {"detail": "Дата начала не может быть позже даты окончания."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        data = ExpenseReportService.get_expenses_by_category(
            user=request.user,
            start_date=start_date,
            end_date=end_date,
        )

        return Response({
            "period": {"start": start_date, "end": end_date},
            "expenses": data,
        })