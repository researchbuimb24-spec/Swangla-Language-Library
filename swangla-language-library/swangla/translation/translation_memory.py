"""Translation memory built from verified/sourced parallel sentence records."""

from __future__ import annotations

from typing import Any

from ..nlp import Tokenizer
from ..sentences import Sentences
from ..unicode_utils import fold_diacritics


class TranslationMemory:
    """Fuzzy token-overlap translation memory (NOT a generative MT engine)."""

    def __init__(self, data_dir: str | None = None) -> None:
        self._tok = Tokenizer()
        self.segments: list[dict[str, Any]] = Sentences(data_dir).all()

    def _tokens(self, text: str) -> set[str]:
        return {fold_diacritics(t) for t in self._tok.tokenize(text) if t}

    def query(
        self,
        source_text: str,
        *,
        direction: str = "lae_to_en",
        variety_scope: str | None = None,
        min_score: float = 0.2,
    ) -> list[dict[str, Any]]:
        """Return matching TM segments with Jaccard similarity confidence score."""
        q_toks = self._tokens(source_text)
        if not q_toks:
            return []

        matches: list[dict[str, Any]] = []
        for seg in self.segments:
            if variety_scope and seg.get("variety_scope") != variety_scope:
                continue
            cand_text = (
                seg["native_text"]
                if direction == "lae_to_en"
                else (seg.get("english_translation") or "")
            )
            c_toks = self._tokens(cand_text)
            if not c_toks:
                continue
            overlap = len(q_toks & c_toks)
            union = len(q_toks | c_toks)
            score = round(overlap / union, 4) if union else 0.0
            if score >= min_score:
                matches.append(
                    {
                        "id": seg["id"],
                        "source": seg["native_text"],
                        "target_english": seg.get("english_translation"),
                        "target_hindi": seg.get("hindi_translation"),
                        "variety_scope": seg["variety_scope"],
                        "score": score,
                        "confidence": "exact_match" if score == 1.0 else "tm_fuzzy_match",
                        "source_id": seg["source_id"],
                        "verification_status": seg["verification_status"],
                    }
                )
        matches.sort(key=lambda m: m["score"], reverse=True)
        return matches
