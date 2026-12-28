"""Persistent authentication, scrypt password security, sessions, and RBAC."""

from .access_control import AccessDeniedError, authorize_token, require_permission
from .authentication import AuthenticationError, Authenticator
from .onboarding import bootstrap_admin, reset_password
from .password_security import MIN_PASSWORD_LENGTH, PasswordPolicyError, hash_password, verify_password
from .permissions import InvalidRoleError, ROLE_PERMISSIONS, VALID_ROLES, role_has_permission, validate_role
from .session_manager import SessionManager
from .user_registry import AuthError, UserRegistry, default_auth_db_path

__all__ = [
    "AccessDeniedError",
    "AuthError",
    "AuthenticationError",
    "Authenticator",
    "InvalidRoleError",
    "MIN_PASSWORD_LENGTH",
    "PasswordPolicyError",
    "ROLE_PERMISSIONS",
    "SessionManager",
    "UserRegistry",
    "VALID_ROLES",
    "authorize_token",
    "bootstrap_admin",
    "default_auth_db_path",
    "hash_password",
    "require_permission",
    "reset_password",
    "role_has_permission",
    "validate_role",
    "verify_password",
]
