"""Token session management storing only SHA-256 token digests in SQLite."""

from __future__ import annotations

import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any

from .user_registry import UserRegistry


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


class SessionManager:
    """Issues, validates, expires, and revokes bearer session tokens."""

    def __init__(self, registry: UserRegistry, *, default_ttl_seconds: int = 3600) -> None:
        self.registry = registry
        self.default_ttl_seconds = default_ttl_seconds

    def create_session(self, user_id: str, *, ttl_seconds: int | None = None) -> dict[str, Any]:
        token = secrets.token_urlsafe(32)
        now = datetime.now(timezone.utc)
        expires = now + timedelta(seconds=ttl_seconds if ttl_seconds is not None else self.default_ttl_seconds)
        with self.registry.conn:
            self.registry.conn.execute(
                "INSERT INTO sessions (token_hash, user_id, created_at, expires_at, revoked) "
                "VALUES (?, ?, ?, ?, 0)",
                (_hash_token(token), user_id, now.isoformat(), expires.isoformat()),
            )
        return {"token": token, "user_id": user_id, "expires_at": expires.isoformat()}

    def validate_session(self, token: str) -> dict[str, Any] | None:
        if not token:
            return None
        row = self.registry.conn.execute(
            "SELECT user_id, expires_at, revoked FROM sessions WHERE token_hash = ?",
            (_hash_token(token),),
        ).fetchone()
        if not row or int(row["revoked"]) == 1:
            return None
        expires = datetime.fromisoformat(row["expires_at"])
        if datetime.now(timezone.utc) >= expires:
            return None
        user = self.registry.get_public(row["user_id"])
        if not user or not user["is_active"]:
            return None
        return user

    def revoke_session(self, token: str) -> bool:
        with self.registry.conn:
            cur = self.registry.conn.execute(
                "UPDATE sessions SET revoked=1 WHERE token_hash = ?",
                (_hash_token(token),),
            )
        return cur.rowcount > 0
