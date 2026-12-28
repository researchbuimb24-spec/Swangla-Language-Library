"""Vocabulary acquisition pipeline supporting CSV, JSON, and SQLite sources."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from .models import EntryValidationError
from .schema_v2 import VocabRecord
from .sqlite_store import SQLiteDictionaryStore
from .store import load_sources_registry


def import_from_sqlite(
    target_store: SQLiteDictionaryStore,
    source_db_path: Path | str,
    *,
    table: str = "entries",
    sources_path: Path | str | None = None,
    batch_size: int = 5000,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Stream records from an external SQLite database into ``target_store``."""
    registry = load_sources_registry(sources_path)
    src_conn = sqlite3.connect(str(source_db_path))
    src_conn.row_factory = sqlite3.Row
    rejected: list[str] = []
    accepted: list[VocabRecord] = []

    try:
        rows = src_conn.execute(f"SELECT * FROM {table}").fetchall()
        for idx, row in enumerate(rows, start=1):
            data = dict(row)
            status = data.get("verification_status") or "sourced_unverified"
            if status in {"documented", "community_verified", "ai_suggested"}:
                rejected.append(
                    f"Row {idx} ({data.get('id')}): cannot bulk-import status '{status}'."
                )
                continue
            sid = data.get("source_id")
            if sid:
                meta = registry.get(sid)
                if meta is None or not meta.get("redistributable", False):
                    rejected.append(
                        f"Row {idx} ({data.get('id')}): source '{sid}' unregistered or non-redistributable."
                    )
                    continue
                data.setdefault("license", meta.get("license"))
            data["verification_status"] = status
            try:
                accepted.append(VocabRecord.from_dict(data))
            except EntryValidationError as exc:
                rejected.append(str(exc))
    finally:
        src_conn.close()

    if dry_run:
        return {"added": len(accepted), "skipped": 0, "rejected": rejected, "dry_run": True}

    res = target_store.bulk_insert(accepted, batch_size=batch_size, skip_existing=True)
    return {**res, "rejected": rejected, "dry_run": False}


def acquisition_breakdown(store: SQLiteDictionaryStore) -> dict[str, Any]:
    """Separate historical, modern, community-verified, and AI-suggested totals."""
    rep = store.progress_report()
    by_status = rep["by_verification_status"]
    historical_count = int(
        store.conn.execute(
            "SELECT COUNT(*) FROM entries WHERE source_id = 'lsi-1909-v3p1'"
        ).fetchone()[0]
    )
    return {
        "target_entries": rep["target_entries"],
        "total_entries": rep["total_entries"],
        "historical_sourced_entries": historical_count,
        "modern_sourced_entries": max(0, rep["total_entries"] - historical_count),
        "community_verified_entries": by_status["community_verified"],
        "documented_entries": by_status["documented"],
        "sourced_unverified_entries": by_status["sourced_unverified"],
        "unverified_entries": by_status["unverified"],
        "ai_suggested_entries": by_status["ai_suggested"],
    }
