from calc.application.services import CalculationService
from core.infrastructure.clock import SystemClock


def get_calculation_service() -> CalculationService:
    return CalculationService(
        clock=lambda: SystemClock().now().date(),
    )