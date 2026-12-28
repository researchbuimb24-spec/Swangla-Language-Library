"""Batch-friendly transliteration engine built on Alphabet / Transliterator."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable

from ..alphabet.system import Transliterator


class TransliterationEngine:
    """High-level transliteration utility keeping provisional outputs flagged."""

    def __init__(self, data_dir: Path | str | None = None) -> None:
        self._base = Transliterator(data_dir=data_dir)

    def roman_to_ipa(self, text: str) -> dict[str, Any]:
        return self._base.lsi_to_approximate_ipa(text)

    def ipa_to_devanagari(self, ipa: str) -> dict[str, Any]:
        return self._base.ipa_to_provisional_devanagari(ipa)

    def roman_to_devanagari(self, text: str) -> dict[str, Any]:
        approx_ipa = self.roman_to_ipa(text)
        deva = self.ipa_to_devanagari(approx_ipa["result"])
        return {
            "input": text,
            "intermediate_ipa": approx_ipa["result"],
            "result": deva["result"],
            "status": "provisional_needs_community_review",
            "warning": (
                "Two-step heuristic conversion (Roman -> approximate IPA -> provisional Devanagari). "
                "Do not use as verified orthography without native-speaker review."
            ),
        }

    def batch_roman_to_ipa(self, texts: Iterable[str]) -> list[dict[str, Any]]:
        return [self.roman_to_ipa(t) for t in texts]
