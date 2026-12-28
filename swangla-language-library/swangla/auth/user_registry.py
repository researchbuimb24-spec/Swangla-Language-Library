"""Persistent SQLite user registry with hashed passwords and audit logging."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..dictionary.store import default_data_dir
from .password_security import hash_password
from .permissions import validate_role


class AuthError(ValueError):
    """Raised on duplicate accounts, missing users, or auth state errors."""


def default_auth_db_path() -> Path:
    return default_data_dir() / "auth.db"


_AUTH_SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id TEXT PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL,
    is_active INTEGER NOT NULL DEFAULT 1,
    display_name TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sessions (
    token_hash TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    revoked INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY(user_id) REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS auth_audit_log (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    actor_id TEXT,
    action TEXT NOT NULL,
    target_id TEXT,
    details TEXT,
    timestamp TEXT NOT NULL
);
"""


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class UserRegistry:
    """Manages persistent accounts; plaintext passwords are never stored."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        self.db_path = Path(db_path) if db_path else default_auth_db_path()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys=ON;")
        self.conn.execute("PRAGMA busy_timeout=5000;")
        self.conn.executescript(_AUTH_SCHEMA)
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def __enter__(self) -> "UserRegistry":
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.close()

    def log_event(self, actor_id: str | None, action: str, target_id: str | None = None, details: str | None = None) -> None:
        with self.conn:
            self.conn.execute(
                "INSERT INTO auth_audit_log (actor_id, action, target_id, details, timestamp) VALUES (?, ?, ?, ?, ?)",
                (actor_id, action, target_id, details, _now_iso()),
            )

    def create_user(
        self,
        *,
        user_id: str,
        username: str,
        password: str,
        role: str,
        display_name: str | None = None,
        actor_id: str | None = "system",
    ) -> dict[str, Any]:
        validate_role(role)
        if not user_id.strip() or not username.strip():
            raise AuthError("user_id and username must be non-empty.")
        pw_hash = hash_password(password)
        now = _now_iso()
        try:
            with self.conn:
                self.conn.execute(
                    "INSERT INTO users VALUES (?, ?, ?, ?, 1, ?, ?, ?)",
                    (user_id.strip(), username.strip(), pw_hash, role, display_name, now, now),
                )
        except sqlite3.IntegrityError as exc:
            raise AuthError(f"Duplicate user_id or username: {exc}") from exc
        self.log_event(actor_id, "user.created", user_id, f"role={role}")
        return self.get_public(user_id) or {}

    def get_internal(self, username_or_id: str) -> dict[str, Any] | None:
        row = self.conn.execute(
            "SELECT * FROM users WHERE username = ? OR user_id = ?",
            (username_or_id, username_or_id),
        ).fetchone()
        return dict(row) if row else None

    def get_public(self, user_id: str) -> dict[str, Any] | None:
        row = self.conn.execute(
            "SELECT user_id, username, role, is_active, display_name, created_at, updated_at "
            "FROM users WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        if not row:
            return None
        d = dict(row)
        d["is_active"] = bool(d["is_active"])
        return d

    def set_active(self, user_id: str, active: bool, *, actor_id: str | None = "admin") -> dict[str, Any]:
        if not self.get_public(user_id):
            raise AuthError(f"Unknown user_id '{user_id}'.")
        with self.conn:
            self.conn.execute(
                "UPDATE users SET is_active=?, updated_at=? WHERE user_id=?",
                (1 if active else 0, _now_iso(), user_id),
            )
            if not active:
                self.conn.execute("UPDATE sessions SET revoked=1 WHERE user_id=?", (user_id,))
        self.log_event(actor_id, "user.activated" if active else "user.deactivated", user_id)
        return self.get_public(user_id) or {}

    def set_role(self, user_id: str, role: str, *, actor_id: str | None = "admin") -> dict[str, Any]:
        validate_role(role)
        if not self.get_public(user_id):
            raise AuthError(f"Unknown user_id '{user_id}'.")
        with self.conn:
            self.conn.execute(
                "UPDATE users SET role=?, updated_at=? WHERE user_id=?",
                (role, _now_iso(), user_id),
            )
        self.log_event(actor_id, "user.role_changed", user_id, f"role={role}")
        return self.get_public(user_id) or {}

    def audit_log(self, limit: int = 100) -> list[dict[str, Any]]:
        rows = self.conn.execute(
            "SELECT event_id, actor_id, action, target_id, details, timestamp "
            "FROM auth_audit_log ORDER BY event_id DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]
