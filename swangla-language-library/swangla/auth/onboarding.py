"""Administrator and researcher onboarding helpers (no fake accounts preloaded)."""

from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any

from .password_security import hash_password
from .user_registry import AuthError, UserRegistry


def bootstrap_admin(
    registry: UserRegistry,
    *,
    username: str,
    user_id: str = "admin-001",
    password: str | None = None,
    display_name: str | None = None,
) -> dict[str, Any]:
    """Create the initial administrator account using env var or explicit password.

    Reads ``SWANGLA_ADMIN_PASSWORD`` if ``password`` is omitted. Refuses to
    create a second admin via bootstrap to prevent unauthorized takeover.
    """
    existing = registry.conn.execute(
        "SELECT COUNT(*) FROM users WHERE role = 'admin'"
    ).fetchone()[0]
    if int(existing) > 0:
        raise AuthError("An administrator account already exists; bootstrap refused.")

    eff_pw = password if password is not None else os.environ.get("SWANGLA_ADMIN_PASSWORD")
    if not eff_pw:
        raise AuthError(
            "Initial admin password must be supplied or set via SWANGLA_ADMIN_PASSWORD."
        )
    return registry.create_user(
        user_id=user_id,
        username=username,
        password=eff_pw,
        role="admin",
        display_name=display_name,
        actor_id="bootstrap",
    )


def reset_password(
    registry: UserRegistry,
    *,
    user_id: str,
    new_password: str,
    actor_id: str,
) -> dict[str, Any]:
    """Reset a user's password and immediately revoke all active sessions."""
    user = registry.get_public(user_id)
    if user is None:
        raise AuthError(f"Unknown user_id '{user_id}'.")
    pw_hash = hash_password(new_password)
    with registry.conn:
        registry.conn.execute(
            "UPDATE users SET password_hash=?, updated_at=? WHERE user_id=?",
            (pw_hash, datetime.now(timezone.utc).isoformat(), user_id),
        )
        registry.conn.execute("UPDATE sessions SET revoked=1 WHERE user_id=?", (user_id,))
    registry.log_event(actor_id, "user.password_reset", user_id)
    return registry.get_public(user_id) or {}
