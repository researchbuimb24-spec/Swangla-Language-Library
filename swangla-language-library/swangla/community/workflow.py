"""Community research submission, consent, audio metadata, and review workflow."""

from __future__ import annotations

import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..dictionary.models import VALID_VARIETY_SCOPES
from ..dictionary.store import default_data_dir

SUBMISSION_TYPES: tuple[str, ...] = ("word", "sentence", "conversation", "audio")
SUBMISSION_STATES: tuple[str, ...] = (
    "pending_review",
    "approved_community_verified",
    "rejected",
    "needs_revision",
)


class WorkflowError(ValueError):
    """Raised on invalid submission, consent, or review state transitions."""


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def default_community_db_path() -> Path:
    return default_data_dir() / "community_submissions.db"


_COMMUNITY_SCHEMA = """
CREATE TABLE IF NOT EXISTS submissions (
    id TEXT PRIMARY KEY,
    submission_type TEXT NOT NULL,
    headword_or_text TEXT NOT NULL,
    translation_english TEXT,
    translation_hindi TEXT,
    dialect TEXT NOT NULL,
    village_origin TEXT,
    source_note TEXT,
    contributor_id TEXT NOT NULL,
    contributor_name_private TEXT,
    public_attribution_allowed INTEGER NOT NULL DEFAULT 0,
    consent_granted INTEGER NOT NULL DEFAULT 0,
    license TEXT NOT NULL DEFAULT 'CC BY 4.0',
    audio_path TEXT,
    audio_sha256 TEXT,
    audio_duration_sec REAL,
    status TEXT NOT NULL DEFAULT 'pending_review',
    reviewer_id TEXT,
    review_reason TEXT,
    version INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS submission_history (
    history_id INTEGER PRIMARY KEY AUTOINCREMENT,
    submission_id TEXT NOT NULL,
    version INTEGER NOT NULL,
    action TEXT NOT NULL,
    actor TEXT NOT NULL,
    status_after TEXT NOT NULL,
    reason TEXT,
    timestamp TEXT NOT NULL,
    snapshot_json TEXT NOT NULL,
    FOREIGN KEY(submission_id) REFERENCES submissions(id)
);
"""


def compute_sha256(file_path: Path | str) -> str:
    """Compute SHA-256 digest of an uploaded audio file for integrity tracking."""
    h = hashlib.sha256()
    with Path(file_path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


class CommunitySubmissionStore:
    """SQLite-backed workflow protecting contributor privacy and review history."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        self.db_path = Path(db_path) if db_path else default_community_db_path()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(_COMMUNITY_SCHEMA)
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def __enter__(self) -> "CommunitySubmissionStore":
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.close()

    def _next_id(self) -> str:
        cnt = int(self.conn.execute("SELECT COUNT(*) FROM submissions").fetchone()[0])
        return f"SUB-{cnt + 1:06d}"

    def _record_history(
        self,
        submission_id: str,
        version: int,
        action: str,
        actor: str,
        status_after: str,
        reason: str | None,
        snapshot: dict[str, Any],
    ) -> None:
        self.conn.execute(
            "INSERT INTO submission_history "
            "(submission_id, version, action, actor, status_after, reason, timestamp, snapshot_json) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                submission_id,
                version,
                action,
                actor,
                status_after,
                reason,
                _now_iso(),
                json.dumps(snapshot, ensure_ascii=False),
            ),
        )

    def submit(
        self,
        *,
        submission_type: str,
        headword_or_text: str,
        dialect: str,
        contributor_id: str,
        consent_granted: bool,
        translation_english: str | None = None,
        translation_hindi: str | None = None,
        village_origin: str | None = None,
        source_note: str | None = None,
        contributor_name: str | None = None,
        public_attribution_allowed: bool = False,
        license_name: str = "CC BY 4.0",
        audio_path: Path | str | None = None,
        audio_duration_sec: float | None = None,
    ) -> str:
        if submission_type not in SUBMISSION_TYPES:
            raise WorkflowError(f"Invalid submission_type '{submission_type}'.")
        if dialect not in VALID_VARIETY_SCOPES:
            raise WorkflowError(f"Invalid dialect '{dialect}'.")
        if not headword_or_text or not headword_or_text.strip():
            raise WorkflowError("headword_or_text must be non-empty.")
        if not consent_granted:
            raise WorkflowError("Explicit contributor consent is required before submission.")

        audio_sha: str | None = None
        audio_str: str | None = None
        if audio_path is not None:
            ap = Path(audio_path)
            if not ap.exists():
                raise WorkflowError(f"Audio file not found: {ap}")
            audio_str = str(ap)
            audio_sha = compute_sha256(ap)

        sub_id = self._next_id()
        now = _now_iso()
        with self.conn:
            self.conn.execute(
                "INSERT INTO submissions VALUES "
                "(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    sub_id,
                    submission_type,
                    headword_or_text.strip(),
                    translation_english,
                    translation_hindi,
                    dialect,
                    village_origin,
                    source_note,
                    contributor_id,
                    contributor_name,
                    1 if public_attribution_allowed else 0,
                    1 if consent_granted else 0,
                    license_name,
                    audio_str,
                    audio_sha,
                    audio_duration_sec,
                    "pending_review",
                    None,
                    None,
                    1,
                    now,
                    now,
                ),
            )
            self._record_history(
                sub_id,
                1,
                "submitted",
                contributor_id,
                "pending_review",
                None,
                self.public_view(sub_id) or {},
            )
        return sub_id

    def approve(self, submission_id: str, *, reviewer_id: str, note: str | None = None) -> None:
        if not reviewer_id or not reviewer_id.strip():
            raise WorkflowError("reviewer_id is required for approval.")
        row = self.conn.execute("SELECT * FROM submissions WHERE id = ?", (submission_id,)).fetchone()
        if row is None:
            raise WorkflowError(f"Unknown submission '{submission_id}'.")
        if int(row["consent_granted"]) != 1:
            raise WorkflowError("Cannot approve submission without recorded contributor consent.")
        new_ver = int(row["version"]) + 1
        with self.conn:
            self.conn.execute(
                "UPDATE submissions SET status=?, reviewer_id=?, review_reason=?, version=?, updated_at=? WHERE id=?",
                ("approved_community_verified", reviewer_id.strip(), note, new_ver, _now_iso(), submission_id),
            )
            self._record_history(
                submission_id,
                new_ver,
                "approved",
                reviewer_id.strip(),
                "approved_community_verified",
                note,
                self.public_view(submission_id) or {},
            )

    def reject(self, submission_id: str, *, reviewer_id: str, reason: str) -> None:
        if not reviewer_id or not reviewer_id.strip():
            raise WorkflowError("reviewer_id is required for rejection.")
        if not reason or not reason.strip():
            raise WorkflowError("A rejection reason is mandatory.")
        row = self.conn.execute("SELECT * FROM submissions WHERE id = ?", (submission_id,)).fetchone()
        if row is None:
            raise WorkflowError(f"Unknown submission '{submission_id}'.")
        new_ver = int(row["version"]) + 1
        with self.conn:
            self.conn.execute(
                "UPDATE submissions SET status=?, reviewer_id=?, review_reason=?, version=?, updated_at=? WHERE id=?",
                ("rejected", reviewer_id.strip(), reason.strip(), new_ver, _now_iso(), submission_id),
            )
            self._record_history(
                submission_id,
                new_ver,
                "rejected",
                reviewer_id.strip(),
                "rejected",
                reason.strip(),
                self.public_view(submission_id) or {},
            )

    def public_view(self, submission_id: str) -> dict[str, Any] | None:
        """Return submission safe for public display (redacts non-consented names)."""
        row = self.conn.execute("SELECT * FROM submissions WHERE id = ?", (submission_id,)).fetchone()
        if row is None:
            return None
        allow_name = bool(row["public_attribution_allowed"])
        return {
            "id": row["id"],
            "submission_type": row["submission_type"],
            "headword_or_text": row["headword_or_text"],
            "translation_english": row["translation_english"],
            "translation_hindi": row["translation_hindi"],
            "dialect": row["dialect"],
            "village_origin": row["village_origin"],
            "source_note": row["source_note"],
            "contributor_attribution": (
                row["contributor_name_private"] if allow_name and row["contributor_name_private"] else "Anonymous contributor"
            ),
            "license": row["license"],
            "audio_sha256": row["audio_sha256"],
            "audio_duration_sec": row["audio_duration_sec"],
            "status": row["status"],
            "reviewer_id": row["reviewer_id"],
            "review_reason": row["review_reason"],
            "version": row["version"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }

    def history(self, submission_id: str) -> list[dict[str, Any]]:
        rows = self.conn.execute(
            "SELECT version, action, actor, status_after, reason, timestamp "
            "FROM submission_history WHERE submission_id = ? ORDER BY version ASC",
            (submission_id,),
        ).fetchall()
        return [dict(r) for r in rows]
