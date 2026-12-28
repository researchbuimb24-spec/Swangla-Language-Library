"""Village-level and dialect-separated research helpers.

IMPORTANT: Does NOT infer dialect differences from spelling similarity alone.
Chamba-Lahuli and general Manchati/Pattani remain strictly distinct.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any

from ..dictionary import DictionaryStore
from ..fieldwork import FieldworkSessionManager
from ..unicode_utils import normalize_search_key


class VillageDialectResearch:
    """Supports village filtering, alternative spellings, and historical vs modern views."""

    def __init__(
        self,
        *,
        dictionary_path: str | None = None,
        fieldwork_db_path: str | None = None,
    ) -> None:
        self.dictionary_path = dictionary_path
        self.fieldwork_db_path = fieldwork_db_path

    def village_stats(self) -> dict[str, Any]:
        with FieldworkSessionManager(self.fieldwork_db_path) as fw:
            vocab = fw.list_vocab()
            sents = fw.list_sentences()
        by_village_vocab = Counter(v.village or "unspecified" for v in vocab)
        by_village_sents = Counter(s.village or "unspecified" for s in sents)
        return {
            "total_field_vocab": len(vocab),
            "total_field_sentences": len(sents),
            "vocab_by_village": dict(sorted(by_village_vocab.items())),
            "sentences_by_village": dict(sorted(by_village_sents.items())),
        }

    def filter_by_village(self, village: str) -> dict[str, Any]:
        with FieldworkSessionManager(self.fieldwork_db_path) as fw:
            vocab = [v.public_dict() for v in fw.list_vocab(village=village)]
            sents = [s.public_dict() for s in fw.list_sentences(village=village)]
        return {"village": village, "vocabulary": vocab, "sentences": sents}

    def dialect_stats(self) -> dict[str, Any]:
        hist = DictionaryStore(self.dictionary_path).load()
        hist_by_dialect = Counter(e.variety_scope for e in hist)
        with FieldworkSessionManager(self.fieldwork_db_path) as fw:
            field_vocab = fw.list_vocab()
            field_sents = fw.list_sentences()
        field_by_dialect = Counter(v.variety_scope for v in field_vocab)
        return {
            "historical_dictionary_by_dialect": dict(sorted(hist_by_dialect.items())),
            "fieldwork_vocab_by_dialect": dict(sorted(field_by_dialect.items())),
            "fieldwork_sentences_by_dialect": dict(
                sorted(Counter(s.variety_scope for s in field_sents).items())
            ),
            "separation_notice": (
                "Chamba-Lahuli, general Manchati/Pattani, Tinani, Bunan, Bodh/Bhoti, "
                "and Hindi are never merged automatically. Differences are not inferred "
                "from spelling similarity alone."
            ),
        }

    def historical_vs_contemporary(self, english_gloss: str) -> dict[str, Any]:
        key = normalize_search_key(english_gloss)
        hist_matches = [
            {"id": e.id, "headword": e.headword, "variety_scope": e.variety_scope, "source_id": e.source_id}
            for e in DictionaryStore(self.dictionary_path).load()
            if e.english and normalize_search_key(e.english) == key
        ]
        with FieldworkSessionManager(self.fieldwork_db_path) as fw:
            contemp_matches = [
                {
                    "submission_id": v.submission_id,
                    "original_spelling": v.original_spelling,
                    "village": v.village,
                    "variety_scope": v.variety_scope,
                    "verification_status": v.verification_status,
                    "speaker_reported_note": v.speaker_reported_note,
                }
                for v in fw.list_vocab()
                if v.english and normalize_search_key(v.english) == key
            ]
        return {
            "english_gloss": english_gloss,
            "historical_forms": hist_matches,
            "contemporary_submissions": contemp_matches,
            "interpretation_warning": (
                "Spelling differences between historical (1909) and contemporary forms "
                "require speaker/phonetic confirmation before claiming dialect divergence."
            ),
        }

    def alternative_spellings_by_gloss(self) -> dict[str, list[dict[str, str]]]:
        grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
        with FieldworkSessionManager(self.fieldwork_db_path) as fw:
            for v in fw.list_vocab():
                if v.english:
                    grouped[normalize_search_key(v.english)].append(
                        {
                            "submission_id": v.submission_id,
                            "spelling": v.original_spelling,
                            "village": v.village or "unspecified",
                            "variety_scope": v.variety_scope,
                        }
                    )
        return {g: items for g, items in grouped.items() if len(items) > 1}
