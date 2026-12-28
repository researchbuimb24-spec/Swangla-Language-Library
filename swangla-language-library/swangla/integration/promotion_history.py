"""Persistent immutable promotion ledger stored in SQLite."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..dictionary.store import default_data_dir


def default_integration_db_path() -> Path:
    return default_data_dir() / "promotion_history.db"


_SCHEMA = """
CREATE TABLE IF NOT EXISTS promotions (
    promotion_id TEXT PRIMARY KEY,
    item_id TEXT NOT NULL,
    target_id TEXT NOT NULL,
    target_type TEXT NOT NULL,
    promoted_by TEXT NOT NULL,
    status TEXT NOT NULL,
    snapshot_json TEXT NOT NULL,
    promoted_at TEXT NOT NULL,
    rolled_back_at TEXT,
    rolled_back_by TEXT,
    rollback_reason TEXT
);
"""


class PromotionHistory:
    """Tracks every promotion and rollback transactionally."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        self.db_path = Path(db_path) if db_path else default_integration_db_path()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA busy_timeout=5000;")
        self.conn.executescript(_SCHEMA)
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def __enter__(self) -> "PromotionHistory":
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.close()

    def record(
        self,
        *,
        promotion_id: str,
        item_id: str,
        target_id: str,
        target_type: str,
        promoted_by: str,
        snapshot: dict[str, Any],
    ) -> None:
        with self.conn:
            self.conn.execute(
                "INSERT INTO promotions VALUES (?, ?, ?, ?, ?, 'promoted', ?, ?, NULL, NULL, NULL)",
                (
                    promotion_id,
                    item_id,
                    target_id,
                    target_type,
                    promoted_by,
                    json.dumps(snapshot, ensure_ascii=False),
                    datetime.now(timezone.utc).isoformat(),
                ),
            )

    def mark_rolled_back(self, promotion_id: str, *, actor_id: str, reason: str) -> None:
        with self.conn:
            self.conn.execute(
                "UPDATE promotions SET status='rolled_back', rolled_back_at=?, rolled_back_by=?, rollback_reason=? "
                "WHERE promotion_id=?",
                (datetime.now(timezone.utc).isoformat(), actor_id, reason, promotion_id),
            )

    def get(self, promotion_id: str) -> dict[str, Any] | None:
        row = self.conn.execute("SELECT * FROM promotions WHERE promotion_id = ?", (promotion_id,)).fetchone()
        return dict(row) if row else None

    def list_all(self) -> list[dict[str, Any]]:
        rows = self.conn.execute("SELECT * FROM promotions ORDER BY promoted_at DESC").fetchall()
        return [dict(r) for r in rows]
