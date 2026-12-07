import csv
import io
from openpyxl import Workbook
from openpyxl.styles import Font

from subscriptions.models import Subscription


HEADERS = [
    "Название",
    "Стоимость",
    "Валюта",
    "Периодичность",
    "Дата следующего списания",
    "Категория",
    "Статус",
]


class ExportService:

    @staticmethod
    def _rows(user):
        qs = (
            Subscription.objects
            .filter(owner=user)
            .select_related("category")
            .order_by("name")
        )
        for sub in qs:
            yield [
                sub.name,
                str(sub.cost),
                sub.currency,
                sub.get_periodicity_display(),
                sub.next_charge_date.strftime("%d.%m.%Y")
                if sub.next_charge_date else "",
                sub.category.name if sub.category else "Без категории",
                sub.get_status_display(),
            ]

    @staticmethod
    def export_to_csv(user) -> io.BytesIO:
        buf = io.StringIO()
        writer = csv.writer(buf, delimiter=";")
        writer.writerow(HEADERS)
        for row in ExportService._rows(user):
            writer.writerow(row)
        return io.BytesIO(buf.getvalue().encode("utf-8-sig"))  # BOM для Excel

    @staticmethod
    def export_to_xlsx(user) -> io.BytesIO:
        wb = Workbook()
        ws = wb.active
        ws.title = "Подписки"

        ws.append(HEADERS)
        for cell in ws[1]:
            cell.font = Font(bold=True)

        for row in ExportService._rows(user):
            ws.append([row[0], float(row[1]), *row[2:]])

        for col in ws.columns:
            width = max(len(str(c.value or "")) for c in col) + 2
            ws.column_dimensions[col[0].column_letter].width = width

        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        return buffer