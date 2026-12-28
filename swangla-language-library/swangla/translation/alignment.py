"""Conservative sentence and phrase alignment utilities."""

from __future__ import annotations

from typing import Any

from ..sentences import Sentences


class Aligner:
    """Provides explicit gloss-backed sentence/phrase alignments only.

    Statistical or neural word alignment is intentionally NOT claimed without
    sufficient parallel Swangla/Pattani corpora.
    """

    def __init__(self, data_dir: str | None = None) -> None:
        self._sentences = Sentences(data_dir).all()

    def align_sentences(self, *, variety_scope: str | None = None) -> list[dict[str, Any]]:
        rows = [
            s
            for s in self._sentences
            if variety_scope is None or s.get("variety_scope") == variety_scope
        ]
        return [
            {
                "id": s["id"],
                "source_text": s["native_text"],
                "english_translation": s["english_translation"],
                "hindi_translation": s.get("hindi_translation"),
                "word_by_word_gloss": s.get("word_by_word"),
                "variety_scope": s["variety_scope"],
                "method": "explicit_source_pair_or_gloss_only",
                "verification_status": s["verification_status"],
            }
            for s in rows
        ]

    def align_phrase_pairs(self) -> list[dict[str, Any]]:
        pairs: list[dict[str, Any]] = []
        for s in self._sentences:
            gloss = s.get("word_by_word") or ""
            for chunk in gloss.replace(".", "").split(","):
                chunk = chunk.strip()
                if "=" in chunk:
                    src, tgt = chunk.split("=", 1)
                    pairs.append(
                        {
                            "sentence_id": s["id"],
                            "source_phrase": src.strip(),
                            "english_gloss": tgt.strip(),
                            "variety_scope": s["variety_scope"],
                            "method": "lsi_interlinear_gloss_extraction",
                        }
                    )
        return pairs
