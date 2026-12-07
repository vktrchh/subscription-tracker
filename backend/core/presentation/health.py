
from datetime import timezone as datetime_timezone

from django.db import DatabaseError, connection

from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from calc.models import ExchangeRate


class HealthCheckView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()

            last_success_at = (
                ExchangeRate.objects
                .order_by("-retrieved_at")
                .values_list("retrieved_at", flat=True)
                .first()
            )

        except DatabaseError:
            return Response(
                {
                    "code": "service_unavailable",
                    "detail": "База данных недоступна.",
                    "fields": {},
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        if last_success_at is not None:
            last_success_at = (
                last_success_at
                .astimezone(datetime_timezone.utc)
                .isoformat()
                .replace("+00:00", "Z")
            )

        return Response(
            {
                "status": "ok",
                "database": "ok",
                "last_exchange_rate_success_at": last_success_at,
            },
            status=status.HTTP_200_OK,
        )
