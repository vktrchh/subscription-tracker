
import logging
from uuid import uuid4

from django.http import HttpRequest, HttpResponse

from core.infrastructure.logging import (
    reset_request_id,
    set_request_id,
)


logger = logging.getLogger("http.request")


class RequestIdMiddleware:
    """Создаёт и сопровождает идентификатор HTTP-запроса."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        request_id = str(uuid4())
        request.request_id = request_id

        token = set_request_id(request_id)

        try:
            response = self.get_response(request)

            response["X-Request-ID"] = request_id

            logger.info(
                "HTTP request completed",
                extra={
                    "http_method": request.method,
                    "http_path": request.path,
                    "status_code": response.status_code,
                },
            )

            return response

        finally:
            reset_request_id(token)
