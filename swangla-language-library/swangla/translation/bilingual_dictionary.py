"""Bilingual lexical lookup preserving dialect separation and missing-data honesty."""

from __future__ import annotations

from typing import Any

from ..dictionary import DictionaryStore
from ..unicode_utils import fold_diacritics

MT_MODEL_STATUS = "no_trained_model_available"


class BilingualDictionary:
    """Lookup across Pattani/Manchad ↔ English and (where documented) ↔ Hindi."""

    def __init__(self, dictionary_path: str | None = None) -> None:
        self.store = DictionaryStore(dictionary_path)
        self.store.load()

    def lookup_english(
        self,
        query: str,
        *,
        variety_scope: str | None = None,
    ) -> list[dict[str, Any]]:
        """Look up Pattani/Manchad words by English gloss or headword."""
        needle = fold_diacritics(query)
        results: list[dict[str, Any]] = []
        for e in self.store.entries:
            if variety_scope and e.variety_scope != variety_scope:
                continue
            hw_match = needle == fold_diacritics(e.headword)
            en_match = e.english and needle == fold_diacritics(e.english)
            if hw_match or en_match:
                results.append(
                    {
                        "id": e.id,
                        "headword": e.headword,
                        "english": e.english,
                        "hindi": e.hindi,
                        "variety_scope": e.variety_scope,
                        "source_id": e.source_id,
                        "source_locator": e.source_locator,
                        "verification_status": e.verification_status,
                        "confidence": "exact_sourced_match",
                    }
                )
        return results

    def lookup_hindi(
        self,
        query: str,
        *,
        variety_scope: str | None = None,
    ) -> dict[str, Any]:
        """Look up documented Hindi glosses (returns empty when undocumented)."""
        needle = fold_diacritics(query)
        hits = [
            e.to_dict()
            for e in self.store.entries
            if (variety_scope is None or e.variety_scope == variety_scope)
            and e.hindi
            and needle in fold_diacritics(e.hindi)
        ]
        return {
            "query": query,
            "matches": hits,
            "status": "available" if hits else "missing_hindi_gloss_in_open_sources",
            "note": (
                "No Hindi glosses are supplied in public-domain LSI (1909) tables; "
                "zero Hindi translations were fabricated."
            ),
        }
