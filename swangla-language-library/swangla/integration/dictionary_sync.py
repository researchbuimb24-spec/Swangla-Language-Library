"""Transactional dictionary sync protecting historical LSI (1909) entries."""

from __future__ import annotations

from typing import Any

from ..dictionary import SQLiteDictionaryStore, VocabRecord


class HistoricalProtectionError(RuntimeError):
    """Raised if any operation tries to overwrite or delete historical data."""


def insert_promoted_vocab(store: SQLiteDictionaryStore, record: VocabRecord) -> None:
    """Insert a newly promoted record transactionally without touching existing rows."""
    if record.source_id == "lsi-1909-v3p1" or record.id.startswith("lae-lsi-"):
        raise HistoricalProtectionError(
            "Cannot promote into reserved historical ID/source namespace ('lsi-1909-v3p1' / 'lae-lsi-*')."
        )
    res = store.bulk_insert([record], skip_existing=True)
    if res["added"] != 1:
        raise ValueError(f"Record '{record.id}' could not be inserted (duplicate ID).")


def rollback_promoted_vocab(store: SQLiteDictionaryStore, target_id: str) -> bool:
    """Delete ONLY a previously promoted non-historical record from SQLite."""
    existing = store.get(target_id)
    if existing is None:
        return False
    if existing.source_id == "lsi-1909-v3p1" or existing.id.startswith("lae-lsi-"):
        raise HistoricalProtectionError(
            f"Refusing to rollback/delete protected historical record '{target_id}'."
        )
    with store.conn:
        store.conn.execute("DELETE FROM entries_fts WHERE id = ?", (target_id,))
        cur = store.conn.execute("DELETE FROM entries WHERE id = ?", (target_id,))
    return cur.rowcount > 0
