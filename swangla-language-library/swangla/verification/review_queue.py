"""SQLite-backed pending review queue with immutable audit history."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..dictionary.models import VALID_VERIFICATION_STATUSES
from ..dictionary.store import default_data_dir
from .quality_checks import run_submission_quality_checks
from .reviewer import AuthorizationError, ReviewerRegistry
from .verification_history import ImmutableHistoryError


class VerificationWorkflowError(ValueError):
    """Raised on invalid review queue operations or AI-promotion attempts."""


def default_review_db_path() -> Path:
    return default_data_dir() / "verification_queue.db"


_QUEUE_SCHEMA = """
CREATE TABLE IF NOT EXISTS review_items (
    item_id TEXT PRIMARY KEY,
    item_type TEXT NOT NULL,
    text TEXT NOT NULL,
    variety_scope TEXT NOT NULL,
    village TEXT,
    current_status TEXT NOT NULL,
    queue_state TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    reviewer_id TEXT,
    reviewer_comment TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS review_history (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id TEXT NOT NULL,
    action TEXT NOT NULL,
    actor_id TEXT NOT NULL,
    status_before TEXT,
    status_after TEXT NOT NULL,
    comment TEXT,
    timestamp TEXT NOT NULL
);
"""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class ReviewQueue:
    """Manages pending verification reviews with strict RBAC and immutable history."""

    def __init__(
        self,
        db_path: Path | str | None = None,
        reviewers: ReviewerRegistry | None = None,
    ) -> None:
        self.db_path = Path(db_path) if db_path else default_review_db_path()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.reviewers = reviewers or ReviewerRegistry()
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(_QUEUE_SCHEMA)
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def __enter__(self) -> "ReviewQueue":
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.close()

    def _log(
        self,
        item_id: str,
        action: str,
        actor_id: str,
        status_before: str | None,
        status_after: str,
        comment: str | None,
    ) -> None:
        self.conn.execute(
            "INSERT INTO review_history (item_id, action, actor_id, status_before, status_after, comment, timestamp) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (item_id, action, actor_id, status_before, status_after, comment, _now()),
        )

    def enqueue(
        self,
        *,
        item_id: str,
        item_type: str,
        payload: dict[str, Any],
        actor_id: str = "submitter",
    ) -> dict[str, Any]:
        text = str(
            payload.get("original_spelling")
            or payload.get("headword")
            or payload.get("native_text")
            or ""
        ).strip()
        variety = str(payload.get("variety_scope") or "unknown")
        status = str(payload.get("verification_status") or "unverified")
        if status not in VALID_VERIFICATION_STATUSES:
            raise VerificationWorkflowError(f"Invalid status '{status}'.")
        if status in {"community_verified", "documented"}:
            raise VerificationWorkflowError(
                f"Items cannot enter review queue already marked '{status}'."
            )

        qc = run_submission_quality_checks(payload, pending_items=self.list_pending())
        now = _now()
        with self.conn:
            self.conn.execute(
                "INSERT INTO review_items VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    item_id,
                    item_type,
                    text,
                    variety,
                    payload.get("village"),
                    status,
                    "pending",
                    json.dumps(payload, ensure_ascii=False),
                    None,
                    None,
                    now,
                    now,
                ),
            )
            self._log(item_id, "enqueued", actor_id, None, status, None)
        return {"item_id": item_id, "queue_state": "pending", "quality_checks": qc}

    def list_pending(self) -> list[dict[str, Any]]:
        rows = self.conn.execute(
            "SELECT * FROM review_items WHERE queue_state = 'pending' ORDER BY created_at"
        ).fetchall()
        return [dict(r) for r in rows]

    def list_all(self, *, queue_state: str | None = None) -> list[dict[str, Any]]:
        if queue_state:
            rows = self.conn.execute(
                "SELECT * FROM review_items WHERE queue_state = ? ORDER BY created_at",
                (queue_state,),
            ).fetchall()
        else:
            rows = self.conn.execute("SELECT * FROM review_items ORDER BY created_at").fetchall()
        return [dict(r) for r in rows]

    def approve(
        self,
        item_id: str,
        *,
        reviewer_id: str,
        target_status: str = "community_verified",
        comment: str | None = None,
    ) -> dict[str, Any]:
        if target_status not in VALID_VERIFICATION_STATUSES:
            raise VerificationWorkflowError(f"Invalid target_status '{target_status}'.")
        row = self.conn.execute("SELECT * FROM review_items WHERE item_id = ?", (item_id,)).fetchone()
        if row is None:
            raise VerificationWorkflowError(f"Unknown review item '{item_id}'.")

        before = str(row["current_status"])
        if before == "ai_suggested" and target_status in {"community_verified", "documented"}:
            raise VerificationWorkflowError(
                f"Item '{item_id}' is 'ai_suggested' and cannot be promoted directly to '{target_status}'."
            )
        payload = json.loads(row["payload_json"])
        if target_status == "community_verified" and not payload.get("consent_granted"):
            raise VerificationWorkflowError(
                f"Item '{item_id}' cannot be marked 'community_verified' without contributor consent."
            )
        self.reviewers.require_permission(reviewer_id, target_status)

        with self.conn:
            self.conn.execute(
                "UPDATE review_items SET current_status=?, queue_state='approved', "
                "reviewer_id=?, reviewer_comment=?, updated_at=? WHERE item_id=?",
                (target_status, reviewer_id, comment, _now(), item_id),
            )
            self._log(item_id, "approved", reviewer_id, before, target_status, comment)
        return {"item_id": item_id, "status": target_status, "queue_state": "approved"}

    def reject(self, item_id: str, *, reviewer_id: str, comment: str) -> dict[str, Any]:
        if not comment or not comment.strip():
            raise VerificationWorkflowError("Rejection requires a non-empty comment/reason.")
        if self.reviewers.get(reviewer_id) is None:
            raise AuthorizationError(f"Unknown reviewer '{reviewer_id}'.")
        row = self.conn.execute("SELECT * FROM review_items WHERE item_id = ?", (item_id,)).fetchone()
        if row is None:
            raise VerificationWorkflowError(f"Unknown review item '{item_id}'.")
        before = str(row["current_status"])
        with self.conn:
            self.conn.execute(
                "UPDATE review_items SET queue_state='rejected', reviewer_id=?, reviewer_comment=?, updated_at=? WHERE item_id=?",
                (reviewer_id, comment.strip(), _now(), item_id),
            )
            self._log(item_id, "rejected", reviewer_id, before, before, comment.strip())
        return {"item_id": item_id, "status": before, "queue_state": "rejected"}

    def request_correction(self, item_id: str, *, reviewer_id: str, comment: str) -> dict[str, Any]:
        if not comment or not comment.strip():
            raise VerificationWorkflowError("Correction request requires a comment.")
        if self.reviewers.get(reviewer_id) is None:
            raise AuthorizationError(f"Unknown reviewer '{reviewer_id}'.")
        row = self.conn.execute("SELECT * FROM review_items WHERE item_id = ?", (item_id,)).fetchone()
        if row is None:
            raise VerificationWorkflowError(f"Unknown review item '{item_id}'.")
        before = str(row["current_status"])
        with self.conn:
            self.conn.execute(
                "UPDATE review_items SET queue_state='needs_correction', reviewer_id=?, reviewer_comment=?, updated_at=? WHERE item_id=?",
                (reviewer_id, comment.strip(), _now(), item_id),
            )
            self._log(item_id, "correction_requested", reviewer_id, before, before, comment.strip())
        return {"item_id": item_id, "status": before, "queue_state": "needs_correction"}

    def history(self, item_id: str) -> list[dict[str, Any]]:
        rows = self.conn.execute(
            "SELECT event_id, item_id, action, actor_id, status_before, status_after, comment, timestamp "
            "FROM review_history WHERE item_id = ? ORDER BY event_id ASC",
            (item_id,),
        ).fetchall()
        return [dict(r) for r in rows]

    def delete_history(self, event_id: int) -> None:
        raise ImmutableHistoryError(
            f"Review history event #{event_id} is immutable and cannot be deleted."
        )
