"""Consistent JSON error handling for DRF APIs."""

import logging

from django.conf import settings
from django.core.exceptions import ObjectDoesNotExist
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError
from django.http import Http404
from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)


class ConflictError(APIException):
    """Exception raised when an action conflicts with existing resource state."""

    status_code = status.HTTP_409_CONFLICT
    default_detail = "The request conflicts with the current state of the resource."
    default_code = "conflict"


def _extract_error_message(data, default_message):
    """Derive a concise human-readable message from DRF error payloads."""
    if isinstance(data, str):
        return data
    if isinstance(data, list) and data:
        first = data[0]
        return str(first) if isinstance(first, (str, int, float)) else default_message
    if isinstance(data, dict):
        if "detail" in data and isinstance(data["detail"], (str, list)):
            return _extract_error_message(data["detail"], default_message)
        if "non_field_errors" in data:
            return _extract_error_message(data["non_field_errors"], default_message)
        # Keep validation messages consistent when field errors are returned.
        return default_message
    return default_message


def _default_message_for_status(code):
    defaults = {
        status.HTTP_400_BAD_REQUEST: "Validation failed.",
        status.HTTP_401_UNAUTHORIZED: "Authentication credentials were not provided or are invalid.",
        status.HTTP_403_FORBIDDEN: "You do not have permission to perform this action.",
        status.HTTP_404_NOT_FOUND: "The requested resource was not found.",
        status.HTTP_405_METHOD_NOT_ALLOWED: "Method not allowed.",
        status.HTTP_409_CONFLICT: "A resource conflict occurred.",
        status.HTTP_500_INTERNAL_SERVER_ERROR: "An unexpected server error occurred.",
    }
    return defaults.get(code, "Request failed.")


def error_response(status_code, message=None, details=None):
    """Build a standard JSON error response payload."""
    msg = message or _default_message_for_status(status_code)
    payload = {
        "success": False,
        "error": {
            "status_code": status_code,
            "message": msg,
        },
    }
    if details is not None:
        payload["error"]["details"] = details
    return Response(payload, status=status_code)


def custom_exception_handler(exc, context):
    """Wrap all DRF and common Django exceptions in a consistent JSON schema."""
    if isinstance(exc, DjangoValidationError):
        details = exc.message_dict if hasattr(exc, "message_dict") else {"non_field_errors": exc.messages}
        return error_response(
            status.HTTP_400_BAD_REQUEST,
            message="Validation failed.",
            details=details,
        )

    if isinstance(exc, (Http404, ObjectDoesNotExist)):
        return error_response(status.HTTP_404_NOT_FOUND)

    response = exception_handler(exc, context)

    if response is not None:
        default_msg = _default_message_for_status(response.status_code)
        raw_data = response.data
        message = _extract_error_message(raw_data, default_msg)

        if isinstance(raw_data, dict) and set(raw_data.keys()) == {"detail"}:
            details = None
        else:
            details = raw_data

        response.data = {
            "success": False,
            "error": {
                "status_code": response.status_code,
                "message": message,
                **({"details": details} if details is not None else {}),
            },
        }
        return response

    if isinstance(exc, IntegrityError):
        logger.warning("Database integrity error in %s: %s", context.get("view"), exc)
        return error_response(
            status.HTTP_409_CONFLICT,
            message="The operation violates a uniqueness or integrity constraint.",
        )

    logger.exception("Unhandled exception in %s", context.get("view"), exc_info=exc)
    details = str(exc) if settings.DEBUG else None
    return error_response(
        status.HTTP_500_INTERNAL_SERVER_ERROR,
        details=details,
    )

