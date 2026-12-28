"""Terminology coverage and missing-translation detector."""

from __future__ import annotations

from typing import Any

from ..dictionary import DictionaryStore


class TerminologyManager:
    """Detects missing English, Hindi, IPA, and POS fields without guessing values."""

    def __init__(self, dictionary_path: str | None = None) -> None:
        self.store = DictionaryStore(dictionary_path)
        self.store.load()

    def missing_translations(self, *, variety_scope: str | None = None) -> dict[str, Any]:
        entries = [
            e
            for e in self.store.entries
            if variety_scope is None or e.variety_scope == variety_scope
        ]
        missing_en = [e.id for e in entries if not e.english]
        missing_hi = [e.id for e in entries if not e.hindi]
        missing_ipa = [e.id for e in entries if not e.ipa]
        missing_pos = [e.id for e in entries if not e.pos]
        return {
            "variety_filter": variety_scope or "all_varieties",
            "total_checked": len(entries),
            "missing_english_count": len(missing_en),
            "missing_hindi_count": len(missing_hi),
            "missing_ipa_count": len(missing_ipa),
            "missing_pos_count": len(missing_pos),
            "missing_english_ids": missing_en,
            "sample_missing_hindi_ids": missing_hi[:20],
        }
