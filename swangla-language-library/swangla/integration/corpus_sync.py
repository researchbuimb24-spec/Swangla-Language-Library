"""Promotes approved sentence submissions into modern_sentences.json ONLY."""

from __future__ import annotations

from pathlib import Path

from ..corpus import CorpusManager, CorpusRecord
from .dictionary_sync import HistoricalProtectionError


def promote_modern_sentence(
    record: CorpusRecord,
    *,
    corpus_dir: Path | str | None = None,
) -> dict[str, int]:
    """Append an approved modern sentence without touching historical_sentences.json."""
    if record.source_id == "lsi-1909-v3p1" or record.id.startswith("CRP-SEN-LSI-"):
        raise HistoricalProtectionError("Cannot modify historical LSI corpus records.")
    cm = CorpusManager(corpus_dir)
    existing = cm.load("modern_sentences")
    if any(r.id == record.id for r in existing):
        raise ValueError(f"Duplicate modern sentence id '{record.id}'.")
    existing.append(record)
    cm.save("modern_sentences", existing, note="Community-promoted modern sentences.")
    return {"total_modern_sentences": len(existing)}


def rollback_modern_sentence(target_id: str, *, corpus_dir: Path | str | None = None) -> bool:
    cm = CorpusManager(corpus_dir)
    existing = cm.load("modern_sentences")
    remaining = [r for r in existing if r.id != target_id]
    if len(remaining) == len(existing):
        return False
    cm.save("modern_sentences", remaining, note="Community-promoted modern sentences.")
    return True
