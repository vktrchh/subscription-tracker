from django.db import models


class ExchangeRate(models.Model):
    base_currency = models.CharField(max_length=3)
    quote_currency = models.CharField(max_length=3)
    date = models.DateField()
    rate = models.DecimalField(
        max_digits=18,
        decimal_places=8,
    )
    fetched_at = models.DateTimeField()

    class Meta:
        db_table = "exchange_rates"
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "base_currency",
                    "quote_currency",
                    "date",
                ],
                name="uq_exchange_rate_pair_date",
            ),
        ]