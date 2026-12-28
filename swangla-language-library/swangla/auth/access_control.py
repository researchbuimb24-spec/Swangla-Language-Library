"""Role-based access control guard helpers."""

from __future__ import annotations

from typing import Any

from .authentication import AuthenticationError, Authenticator
from .permissions import role_has_permission


class AccessDeniedError(PermissionError):
    """Raised when an authenticated user lacks a required permission."""


def require_permission(user: dict[str, Any] | None, permission: str) -> dict[str, Any]:
    """Assert that ``user`` is active and holds ``permission``."""
    if not user or not user.get("is_active", False):
        raise AuthenticationError("Authentication required.")
    role = str(user.get("role") or "")
    if not role_has_permission(role, permission):
        raise AccessDeniedError(
            f"Role '{role}' does not have permission '{permission}'."
        )
    return user


def authorize_token(auth: Authenticator, token: str | None, permission: str) -> dict[str, Any]:
    """Authenticate ``token`` and enforce ``permission`` in one call."""
    user = auth.authenticate_token(token)
    return require_permission(user, permission)
