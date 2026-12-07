from decimal import Decimal
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from calc.services import get_calculation_service


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def summary(request):
    svc = get_calculation_service()
    limit = getattr(request.user.settings, "monthly_limit", None)  # F_Calc_12
    base = request.user.base_currency
    return Response(svc.monthly_summary(request.user.pk, base, limit))


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def forecast(request):
    months = int(request.query_params.get("months", 3))
    if not 1 <= months <= 12:
        return Response({"code": "validation_error",
                         "detail": "months должен быть 1..12"}, status=400)
    svc = get_calculation_service()
    return Response([mf.__dict__ for mf in svc.forecast(
        request.user.pk, request.user.base_currency, months)])


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def calendar(request):
    svc = get_calculation_service()
    return Response(svc.calendar(request.user.pk, request.user.base_currency, 30))
