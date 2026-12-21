"""Consistent JSON exception handling for internal REST endpoints."""
import logging
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    if isinstance(exc, DjangoValidationError):
        detail = exc.message_dict if hasattr(exc, "message_dict") else exc.messages
        return Response(
            {"error": "validation_error", "detail": detail},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if isinstance(exc, IntegrityError):
        logger.warning("Database integrity error: %s", exc)
        return Response(
            {
                "error": "integrity_error",
                "detail": "A record with conflicting unique values or invalid references already exists.",
            },
            status=status.HTTP_409_CONFLICT,
        )

    response = exception_handler(exc, context)
    if response is not None:
        return Response(
            {
                "error": getattr(exc, "default_code", "request_error"),
                "detail": response.data,
                "status_code": response.status_code,
            },
            status=response.status_code,
        )

    logger.exception("Unhandled server exception in %s", context.get("view"))
    return Response(
        {
            "error": "internal_server_error",
            "detail": "An unexpected internal server error occurred.",
            "status_code": 500,
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
