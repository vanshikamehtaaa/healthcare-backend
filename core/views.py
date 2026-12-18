"""Global error handlers and lightweight health check endpoint."""

from django.http import JsonResponse
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


@api_view(["GET"])
@permission_classes([AllowAny])
def health_check(request):
    """Simple liveness endpoint for monitoring and smoke checks."""
    return Response(
        {"success": True, "status": "ok"},
        status=status.HTTP_200_OK,
    )


def _json_error(status_code, message):
    return JsonResponse(
        {
            "success": False,
            "error": {
                "status_code": status_code,
                "message": message,
            },
        },
        status=status_code,
    )


def bad_request_handler(request, exception=None):
    return _json_error(status.HTTP_400_BAD_REQUEST, "Bad request.")


def permission_denied_handler(request, exception=None):
    return _json_error(status.HTTP_403_FORBIDDEN, "Permission denied.")


def not_found_handler(request, exception=None):
    return _json_error(status.HTTP_404_NOT_FOUND, "The requested endpoint was not found.")


def server_error_handler(request):
    return _json_error(
        status.HTTP_500_INTERNAL_SERVER_ERROR,
        "An unexpected server error occurred.",
    )

