
from django.db import DatabaseError, connection

from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthCheckView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()

        except DatabaseError:
            return Response(
                {
                    "code": "service_unavailable",
                    "detail": "База данных недоступна.",
                    "fields": {},
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        return Response(
            {
                "status": "ok",
                "database": "ok",
                "last_exchange_rate_success_at": None,
            },
            status=status.HTTP_200_OK,
        )
