from django.conf import settings
from django.db import models


class Category(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="categories",
        verbose_name="Владелец",
    )
    name = models.CharField("Название", max_length=30)

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        constraints = [
            models.UniqueConstraint(
                fields=["owner", "name"],
                name="uniq_category_owner_name",
            ),
        ]
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name