"""Reusable DRF permission classes."""

from rest_framework.permissions import BasePermission


class IsCreator(BasePermission):
    """Allow access only to the user who created the object."""

    message = "You do not have permission to access this record."

    def has_object_permission(self, request, view, obj):
        return getattr(obj, "created_by_id", None) == request.user.id

