"""Role-based access control permissions for all domain endpoints."""
from rest_framework.permissions import BasePermission, SAFE_METHODS
from .models import RoleChoices


def _role(user) -> str | None:
    if not user or not user.is_authenticated:
        return None
    if user.is_superuser:
        return RoleChoices.SUPER_ADMIN
    return user.role


class IsSuperAdmin(BasePermission):
    def has_permission(self, request, view):
        return _role(request.user) == RoleChoices.SUPER_ADMIN


class IsAdminUserRole(BasePermission):
    """Super Administrator or Organization Administrator."""

    def has_permission(self, request, view):
        return _role(request.user) in (RoleChoices.SUPER_ADMIN, RoleChoices.ORG_ADMIN)


class IsAdminOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return bool(request.user and request.user.is_authenticated)
        return _role(request.user) in (RoleChoices.SUPER_ADMIN, RoleChoices.ORG_ADMIN)


class IsMaintenanceOrAdmin(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return bool(request.user and request.user.is_authenticated)
        return _role(request.user) in (
            RoleChoices.SUPER_ADMIN,
            RoleChoices.ORG_ADMIN,
            RoleChoices.MAINTENANCE_ENGINEER,
        )


class IsSustainabilityOrAdmin(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return bool(request.user and request.user.is_authenticated)
        return _role(request.user) in (
            RoleChoices.SUPER_ADMIN,
            RoleChoices.ORG_ADMIN,
            RoleChoices.SUSTAINABILITY_MANAGER,
        )


class IsStaffOperatorOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return bool(request.user and request.user.is_authenticated)
        return _role(request.user) in (
            RoleChoices.SUPER_ADMIN,
            RoleChoices.ORG_ADMIN,
            RoleChoices.MAINTENANCE_ENGINEER,
            RoleChoices.SUSTAINABILITY_MANAGER,
        )
