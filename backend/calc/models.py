
from django.db import models


class ExchangeRate(models.Model):
    base_currency = models.CharField(max_length=3)
    quote_currency = models.CharField(max_length=3)
    rate_date = models.DateField()
    rate = models.DecimalField(
        max_digits=18,
        decimal_places=8,
    )
    retrieved_at = models.DateTimeField()

    class Meta:
        db_table = "exchange_rates"
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "base_currency",
                    "quote_currency",
                    "rate_date",
                ],
                name="uq_exchange_rate_pair_date",
            ),
        ]
