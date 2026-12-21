from decimal import Decimal

from rest_framework import serializers


class ExchangeRateSerializer(serializers.Serializer):
    base_currency = serializers.CharField()
    quote_currency = serializers.CharField()
    rate = serializers.CharField()
    date = serializers.DateField()
    stale = serializers.BooleanField()


class SummarySerializer(serializers.Serializer):
    total = serializers.CharField()
    year_total = serializers.CharField()
    currency = serializers.CharField()
    limit = serializers.CharField(allow_null=True)
    over_limit = serializers.CharField()
    stale_rate = serializers.BooleanField()
    stale_rate_date = serializers.DateField(allow_null=True)
    exchange_rates = ExchangeRateSerializer(many=True)


class ForecastQuerySerializer(serializers.Serializer):
    months = serializers.IntegerField(
        min_value=1,
        max_value=12,
        default=3,
    )


class ForecastMonthSerializer(serializers.Serializer):
    month = serializers.CharField()
    total = serializers.DecimalField(
        max_digits=24,
        decimal_places=2,
        coerce_to_string=True,
    )
    count = serializers.IntegerField()
    currency = serializers.CharField()


class CalendarEventSerializer(serializers.Serializer):
    date = serializers.DateField()
    subscription_id = serializers.IntegerField()
    name = serializers.CharField()
    amount = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        coerce_to_string=True,
    )
    currency = serializers.CharField()


class LimitUpdateSerializer(serializers.Serializer):
    limit = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=Decimal("0.01"),
        max_value=Decimal("999999999.99"),
        allow_null=True,
    )


class LimitResponseSerializer(serializers.Serializer):
    limit = serializers.DecimalField(
        source="monthly_limit",
        max_digits=12,
        decimal_places=2,
        allow_null=True,
        coerce_to_string=True,
    )
    currency = serializers.CharField(
        source="base_currency",
    )