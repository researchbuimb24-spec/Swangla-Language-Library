"""Role definitions and permission matrix for persistent RBAC."""

from __future__ import annotations

VALID_ROLES: tuple[str, ...] = (
    "admin",
    "researcher",
    "reviewer",
    "community_contributor",
)

ROLE_PERMISSIONS: dict[str, frozenset[str]] = {
    "admin": frozenset(
        {
            "users.manage",
            "audit.read",
            "dictionary.read",
            "submission.create",
            "review.read",
            "review.decide",
            "review.community_verify",
            "review.mark_documented",
            "promotion.preview",
            "promotion.execute",
            "promotion.rollback",
            "audio.read_consented",
            "audio.manage",
            "reports.read",
        }
    ),
    "researcher": frozenset(
        {
            "dictionary.read",
            "submission.create",
            "review.read",
            "review.mark_documented",
            "promotion.preview",
            "audio.read_consented",
            "reports.read",
        }
    ),
    "reviewer": frozenset(
        {
            "dictionary.read",
            "submission.create",
            "review.read",
            "review.decide",
            "review.community_verify",
            "promotion.preview",
            "audio.read_consented",
            "reports.read",
        }
    ),
    "community_contributor": frozenset(
        {
            "dictionary.read",
            "submission.create",
            "audio.read_consented",
        }
    ),
}


class InvalidRoleError(ValueError):
    """Raised when an unsupported role is supplied."""


def validate_role(role: str) -> str:
    if role not in VALID_ROLES:
        raise InvalidRoleError(f"Invalid role '{role}'. Allowed: {VALID_ROLES}.")
    return role


def role_has_permission(role: str, permission: str) -> bool:
    return permission in ROLE_PERMISSIONS.get(role, frozenset())
