from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("notifications", "0001_initial"),
    ]

    operations = [
        migrations.RemoveConstraint(
            model_name="notification",
            name="unique_notification_per_period",
        ),
        migrations.AlterField(
            model_name="notification",
            name="max_attempts",
            field=models.PositiveIntegerField(default=4),
        ),
        migrations.AddConstraint(
            model_name="notification",
            constraint=models.UniqueConstraint(
                fields=("user", "subscription", "type", "period_key"),
                condition=models.Q(period_key__isnull=False),
                name="unique_notification_per_period",
            ),
        ),
    ]