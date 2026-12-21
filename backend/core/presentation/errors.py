from django.core.exceptions import ValidationError as DjangoValidationError
from collections.abc import Mapping
from typing import Any

from rest_framework.exceptions import (
    ValidationError as DRFValidationError,
)
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

from core.domain.exceptions import CoreError


def _flatten_messages(value: Any) -> list[str]:
    """Преобразует ошибки DRF в список текстовых сообщений."""

    if isinstance(value, Mapping):
        messages = []

        for key, nested_value in value.items():
            for message in _flatten_messages(nested_value):
                messages.append(f"{key}: {message}")

        return messages

    if isinstance(value, (list, tuple)):
        return [
            message
            for item in value
            for message in _flatten_messages(item)
        ]

    return [str(value)]


def _get_validation_fields(data: Any) -> dict[str, list[str]]:
    """Преобразует ошибки валидации в формат полей HLD."""

    if not isinstance(data, Mapping):
        return {
            "non_field_errors": _flatten_messages(data)
        }

    fields = {}

    for field, errors in data.items():
        field_name = (
            "non_field_errors"
            if field == "detail"
            else str(field)
        )

        fields[field_name] = _flatten_messages(errors)

    return fields


def exception_handler(exc: Exception, context: dict) -> Response:
    """
    Единый обработчик ошибок приложения.

    Поддерживает CoreError и стандартные исключения DRF.
    """
    if isinstance(exc, DjangoValidationError):
        fields = (
            exc.message_dict
            if hasattr(exc, "error_dict")
            else {"non_field_errors": exc.messages}
        )

        return Response(
            {
                "code": "validation_error",
                "detail": "; ".join(exc.messages),
                "fields": fields,
            },
            status=400,
        )

    if isinstance(exc, CoreError):
        data = {
            "code": exc.code,
            "detail": exc.detail,
            "fields": exc.fields or {},
        }

        return Response(data, status=exc.status_code)

    response = drf_exception_handler(exc, context)

    if response is None:

        return Response(
            {
                "code": "internal_error",
                "detail": "Внутренняя ошибка сервера.",
                "fields": {},
            },
            status=500,
        )

    if isinstance(exc, DRFValidationError):
        response.data = {
            "code": "validation_error",
            "detail": "Переданные данные некорректны.",
            "fields": _get_validation_fields(response.data),
        }

        return response


    status_codes = {
        401: "authentication_required",
        403: "permission_denied",
        404: "not_found",
        409: "conflict",
        503: "service_unavailable",
    }

    error_code = status_codes.get(
        response.status_code,
        getattr(exc, "default_code", "api_error"),
    )

    response_data = response.data

    if isinstance(response_data, Mapping):
        detail = response_data.get("detail", "Ошибка запроса.")
    else:
        detail = response_data

    response.data = {
        "code": error_code,
        "detail": str(detail),
        "fields": {},
    }

    return response
