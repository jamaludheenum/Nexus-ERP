from rest_framework.permissions import BasePermission
from .models import User


class IsAdmin(BasePermission):
    """Allows access only to Admin / Owner users (or Django superusers)."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and (request.user.role == User.Role.ADMIN or request.user.is_superuser)
        )


class IsManagerOrAdmin(BasePermission):
    """Allows access to Store Managers and Admins."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and (
                request.user.role in (User.Role.ADMIN, User.Role.MANAGER)
                or request.user.is_superuser
            )
        )