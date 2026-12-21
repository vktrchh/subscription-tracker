from drf_spectacular.utils import extend_schema
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from accounts.services import get_user_settings_service
from calc.application.exchange_rates import ExchangeRateUnavailable
from calc.services import get_calculation_service
from core.domain.exceptions import ServiceUnavailableError

from calc.serializers import (
    SummarySerializer,
    ForecastQuerySerializer,
    ForecastMonthSerializer,
    CalendarEventSerializer,
    LimitUpdateSerializer,
    LimitResponseSerializer,
)


@extend_schema(responses=SummarySerializer)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def summary(request):
    settings = get_user_settings_service().get_settings(
        request.user.pk,
    )

    svc = get_calculation_service()

    try:
        result = svc.monthly_summary(
            request.user.pk,
            settings.base_currency,
            settings.monthly_limit,
        )
    except ExchangeRateUnavailable as exc:
        raise ServiceUnavailableError(
            "Не удалось получить курс валют."
        ) from exc

    return Response(SummarySerializer(result).data)


@extend_schema(
    parameters=[ForecastQuerySerializer],
    responses=ForecastMonthSerializer(many=True),
)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def forecast(request):
    query = ForecastQuerySerializer(
        data=request.query_params,
    )
    query.is_valid(raise_exception=True)

    settings = get_user_settings_service().get_settings(
        request.user.pk,
    )

    svc = get_calculation_service()

    try:
        result = svc.forecast(
            request.user.pk,
            settings.base_currency,
            query.validated_data["months"],
        )
    except ExchangeRateUnavailable as exc:
        raise ServiceUnavailableError(
            "Не удалось получить курс валют."
        ) from exc

    return Response(
        ForecastMonthSerializer(result, many=True).data,
    )


@extend_schema(
    responses=CalendarEventSerializer(many=True),
)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def calendar(request):
    svc = get_calculation_service()

    result = svc.calendar(
        request.user.pk,
        days=30,
    )

    return Response(
        CalendarEventSerializer(result, many=True).data,
    )


@extend_schema(
    request=LimitUpdateSerializer,
    responses=LimitResponseSerializer,
)
@api_view(["PUT"])
@permission_classes([IsAuthenticated])
def update_limit(request):
    serializer = LimitUpdateSerializer(
        data=request.data,
    )
    serializer.is_valid(raise_exception=True)

    settings = get_user_settings_service().set_monthly_limit(
        request.user.pk,
        serializer.validated_data["limit"],
    )

    return Response(
        LimitResponseSerializer(settings).data,
    )