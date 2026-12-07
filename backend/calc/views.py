from decimal import Decimal
from calc.application.exchange_rates import ExchangeRateUnavailable
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from calc.services import get_calculation_service


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def summary(request):
    svc = get_calculation_service()
    limit = getattr(request.user.settings, "monthly_limit", None)
    base = request.user.base_currency

    try:
        result = svc.monthly_summary(
            request.user.pk,
            base,
            limit,
        )
    except ExchangeRateUnavailable as exc:
        return Response(
            {
                "code": "exchange_rate_unavailable",
                "detail": str(exc),
            },
            status=503,
        )

    return Response(result)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def forecast(request):
    months = int(request.query_params.get("months", 3))

    if not 1 <= months <= 12:
        return Response(
            {
                "code": "validation_error",
                "detail": "months должен быть 1..12",
            },
            status=400,
        )

    svc = get_calculation_service()

    try:
        result = svc.forecast(
            request.user.pk,
            request.user.base_currency,
            months,
        )
    except ExchangeRateUnavailable as exc:
        return Response(
            {
                "code": "exchange_rate_unavailable",
                "detail": str(exc),
            },
            status=503,
        )

    return Response([mf.__dict__ for mf in result])


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def calendar(request):
    svc = get_calculation_service()
    return Response(svc.calendar(request.user.pk, request.user.base_currency, 30))
