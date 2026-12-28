"""Conflict detection before promoting approved submissions into main datasets."""

from __future__ import annotations

from typing import Any

from ..dictionary import SQLiteDictionaryStore
from ..unicode_utils import normalize_search_key


def detect_vocab_conflicts(
    store: SQLiteDictionaryStore,
    *,
    entry_id: str,
    headword: str,
    variety_scope: str,
) -> dict[str, Any]:
    """Detect ID collisions or same-variety headword conflicts without modifying data."""
    id_conflict = store.get(entry_id) is not None
    key = normalize_search_key(headword)
    rows = store.conn.execute(
        "SELECT id, headword, source_id, verification_status FROM entries "
        "WHERE search_key = ? AND variety_scope = ?",
        (key, variety_scope),
    ).fetchall()
    hw_conflicts = [dict(r) for r in rows]
    has_historical_conflict = any(c["source_id"] == "lsi-1909-v3p1" for c in hw_conflicts)
    return {
        "has_conflict": id_conflict or bool(hw_conflicts),
        "id_conflict": id_conflict,
        "headword_conflicts": hw_conflicts,
        "protects_historical_entry": has_historical_conflict,
    }
