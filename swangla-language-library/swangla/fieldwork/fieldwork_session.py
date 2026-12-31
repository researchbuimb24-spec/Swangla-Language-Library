"""Persistent SQLite fieldwork session store (separate from historical swangla.db)."""

from __future__ import annotations

import json
import sqlite3
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..dictionary.store import default_data_dir
from .sentence_collector import SentenceSubmission
from .speaker_registry import FieldworkError
from .vocabulary_collector import VocabSubmission


def default_fieldwork_db_path() -> Path:
    return default_data_dir() / "fieldwork.db"


_SCHEMA = """
CREATE TABLE IF NOT EXISTS fieldwork_sessions (
    session_id TEXT PRIMARY KEY,
    researcher_id TEXT NOT NULL,
    village TEXT,
    variety_scope TEXT NOT NULL,
    session_date TEXT,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS vocab_submissions (
    submission_id TEXT PRIMARY KEY,
    session_id TEXT,
    payload_json TEXT NOT NULL,
    village TEXT,
    variety_scope TEXT NOT NULL,
    verification_status TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sentence_submissions (
    submission_id TEXT PRIMARY KEY,
    session_id TEXT,
    payload_json TEXT NOT NULL,
    village TEXT,
    variety_scope TEXT NOT NULL,
    verification_status TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""


class FieldworkSessionManager:
    """Persists fieldwork sessions and submissions separately from historical data."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        self.db_path = Path(db_path) if db_path else default_fieldwork_db_path()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(_SCHEMA)
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def __enter__(self) -> "FieldworkSessionManager":
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.close()

    def _next_id(self, table: str, prefix: str) -> str:
        col = "session_id" if table == "fieldwork_sessions" else "submission_id"
        seq = int(self.conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]) + 1
        while True:
            cand = f"{prefix}-{seq:06d}"
            exists = self.conn.execute(
                f"SELECT 1 FROM {table} WHERE {col} = ?", (cand,)
            ).fetchone()
            if not exists:
                return cand
            seq += 1

    def next_vocab_id(self) -> str:
        """Return a collision-free sequential ``FWV-000001`` submission ID."""
        return self._next_id("vocab_submissions", "FWV")

    def next_sentence_id(self) -> str:
        """Return a collision-free sequential ``FWS-000001`` submission ID."""
        return self._next_id("sentence_submissions", "FWS")

    def try_update_status(self, submission_id: str, item_type: str, new_status: str) -> bool:
        """Update submission status if it exists in this DB; return True if updated."""
        table = "vocab_submissions" if item_type == "word" else "sentence_submissions"
        row = self.conn.execute(
            f"SELECT payload_json FROM {table} WHERE submission_id = ?", (submission_id,)
        ).fetchone()
        if not row:
            return False
        payload = json.loads(row[0])
        payload["verification_status"] = new_status
        with self.conn:
            self.conn.execute(
                f"UPDATE {table} SET verification_status=?, payload_json=? WHERE submission_id=?",
                (new_status, json.dumps(payload, ensure_ascii=False), submission_id),
            )
        return True

    def start_session(
        self,
        *,
        researcher_id: str,
        variety_scope: str,
        village: str | None = None,
        session_date: str | None = None,
        notes: str = "",
        session_id: str | None = None,
    ) -> str:
        sid = session_id or self._next_id("fieldwork_sessions", "SES")
        with self.conn:
            self.conn.execute(
                "INSERT INTO fieldwork_sessions VALUES (?, ?, ?, ?, ?, ?, ?)",
                (sid, researcher_id, village, variety_scope, session_date, notes, datetime.now(timezone.utc).isoformat()),
            )
        return sid

    def add_vocab(self, sub: VocabSubmission, *, session_id: str | None = None) -> str:
        sub.validate()
        sid = sub.submission_id
        exists = self.conn.execute(
            "SELECT 1 FROM vocab_submissions WHERE submission_id = ?", (sid,)
        ).fetchone()
        if exists:
            raise FieldworkError(f"Duplicate vocab submission_id '{sid}'.")
        with self.conn:
            self.conn.execute(
                "INSERT INTO vocab_submissions VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    sid,
                    session_id,
                    json.dumps(asdict(sub), ensure_ascii=False),
                    sub.village,
                    sub.variety_scope,
                    sub.verification_status,
                    sub.created_at or datetime.now(timezone.utc).isoformat(),
                ),
            )
        return sid

    def add_sentence(self, sub: SentenceSubmission, *, session_id: str | None = None) -> str:
        sub.validate()
        sid = sub.submission_id
        exists = self.conn.execute(
            "SELECT 1 FROM sentence_submissions WHERE submission_id = ?", (sid,)
        ).fetchone()
        if exists:
            raise FieldworkError(f"Duplicate sentence submission_id '{sid}'.")
        with self.conn:
            self.conn.execute(
                "INSERT INTO sentence_submissions VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    sid,
                    session_id,
                    json.dumps(asdict(sub), ensure_ascii=False),
                    sub.village,
                    sub.variety_scope,
                    sub.verification_status,
                    sub.created_at or datetime.now(timezone.utc).isoformat(),
                ),
            )
        return sid

    def list_vocab(
        self,
        *,
        village: str | None = None,
        variety_scope: str | None = None,
        status: str | None = None,
    ) -> list[VocabSubmission]:
        where: list[str] = []
        params: list[Any] = []
        if village:
            where.append("village = ?")
            params.append(village)
        if variety_scope:
            where.append("variety_scope = ?")
            params.append(variety_scope)
        if status:
            where.append("verification_status = ?")
            params.append(status)
        sql = f"SELECT payload_json FROM vocab_submissions {'WHERE ' + ' AND '.join(where) if where else ''} ORDER BY submission_id"
        return [
            VocabSubmission(**json.loads(r[0]))
            for r in self.conn.execute(sql, params).fetchall()
        ]

    def list_sentences(
        self,
        *,
        village: str | None = None,
        variety_scope: str | None = None,
        status: str | None = None,
    ) -> list[SentenceSubmission]:
        where: list[str] = []
        params: list[Any] = []
        if village:
            where.append("village = ?")
            params.append(village)
        if variety_scope:
            where.append("variety_scope = ?")
            params.append(variety_scope)
        if status:
            where.append("verification_status = ?")
            params.append(status)
        sql = f"SELECT payload_json FROM sentence_submissions {'WHERE ' + ' AND '.join(where) if where else ''} ORDER BY submission_id"
        return [
            SentenceSubmission(**json.loads(r[0]))
            for r in self.conn.execute(sql, params).fetchall()
        ]

    def update_vocab_status(self, submission_id: str, new_status: str) -> None:
        row = self.conn.execute(
            "SELECT payload_json FROM vocab_submissions WHERE submission_id = ?", (submission_id,)
        ).fetchone()
        if not row:
            raise FieldworkError(f"Unknown vocab submission '{submission_id}'.")
        payload = json.loads(row[0])
        payload["verification_status"] = new_status
        with self.conn:
            self.conn.execute(
                "UPDATE vocab_submissions SET verification_status=?, payload_json=? WHERE submission_id=?",
                (new_status, json.dumps(payload, ensure_ascii=False), submission_id),
            )

    def update_sentence_status(self, submission_id: str, new_status: str) -> None:
        row = self.conn.execute(
            "SELECT payload_json FROM sentence_submissions WHERE submission_id = ?", (submission_id,)
        ).fetchone()
        if not row:
            raise FieldworkError(f"Unknown sentence submission '{submission_id}'.")
        payload = json.loads(row[0])
        payload["verification_status"] = new_status
        with self.conn:
            self.conn.execute(
                "UPDATE sentence_submissions SET verification_status=?, payload_json=? WHERE submission_id=?",
                (new_status, json.dumps(payload, ensure_ascii=False), submission_id),
            )
