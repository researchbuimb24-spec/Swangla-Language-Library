"""Authentication service enforcing active accounts and constant-time password checks."""

from __future__ import annotations

from typing import Any

from .password_security import verify_password
from .session_manager import SessionManager
from .user_registry import AuthError, UserRegistry


class AuthenticationError(PermissionError):
    """Raised when login or token validation fails."""


class Authenticator:
    """High-level login, logout, and session-verification service."""

    def __init__(self, registry: UserRegistry, *, default_ttl_seconds: int = 3600) -> None:
        self.registry = registry
        self.sessions = SessionManager(registry, default_ttl_seconds=default_ttl_seconds)

    def login(self, username: str, password: str, *, ttl_seconds: int | None = None) -> dict[str, Any]:
        user = self.registry.get_internal(username)
        if user is None or not verify_password(password, user["password_hash"]):
            self.registry.log_event(username, "auth.login_failed", None, "invalid_credentials")
            raise AuthenticationError("Invalid username or password.")
        if not bool(user["is_active"]):
            self.registry.log_event(user["user_id"], "auth.login_failed", user["user_id"], "account_deactivated")
            raise AuthenticationError("Account is deactivated.")
        sess = self.sessions.create_session(user["user_id"], ttl_seconds=ttl_seconds)
        self.registry.log_event(user["user_id"], "auth.login_succeeded", user["user_id"])
        return {**sess, "user": self.registry.get_public(user["user_id"])}

    def logout(self, token: str) -> bool:
        user = self.sessions.validate_session(token)
        ok = self.sessions.revoke_session(token)
        if user:
            self.registry.log_event(user["user_id"], "auth.logout", user["user_id"])
        return ok

    def authenticate_token(self, token: str | None) -> dict[str, Any]:
        if not token:
            raise AuthenticationError("Missing session token.")
        user = self.sessions.validate_session(token)
        if user is None:
            raise AuthenticationError("Invalid, revoked, or expired session token.")
        return user
