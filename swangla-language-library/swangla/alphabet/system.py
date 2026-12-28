"""Alphabet, orthography, pronunciation guide, and transliteration helpers."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..dictionary.store import default_data_dir
from ..unicode_utils import normalize_nfc


class Alphabet:
    """Provides access to Pattani/Manchad alphabet, orthography, and pronunciation data."""

    def __init__(self, data_dir: Path | str | None = None) -> None:
        self.data_dir = Path(data_dir) if data_dir else default_data_dir()

    def _load(self, filename: str) -> dict[str, Any]:
        return json.loads((self.data_dir / filename).read_text(encoding="utf-8"))

    def entries(self, segment_class: str | None = None) -> list[dict[str, Any]]:
        """Return alphabet/sound entries (optionally filtered to vowel/consonant)."""
        items = list(self._load("alphabet.json")["letters"])
        if segment_class:
            return [x for x in items if x.get("segment_class") == segment_class]
        return items

    def vowels(self) -> list[dict[str, Any]]:
        return self.entries(segment_class="vowel")

    def consonants(self) -> list[dict[str, Any]]:
        return self.entries(segment_class="consonant")

    def orthography(self) -> dict[str, Any]:
        return self._load("orthography.json")

    def pronunciation_guide(self) -> dict[str, Any]:
        return self._load("pronunciation_guide.json")

    def transliteration_table(self) -> dict[str, Any]:
        return self._load("transliteration_table.json")

    def lookup(self, character: str) -> dict[str, Any] | None:
        for item in self.entries():
            if item["character"] == character or item["ipa"] == character:
                return item
        return None


class Transliterator:
    """Rule-based helper mapping between documented Roman/IPA/provisional Devanagari.

    Outputs marked provisional are explicitly flagged and must NOT be treated
    as community-standardized orthography without verification.
    """

    def __init__(self, data_dir: Path | str | None = None) -> None:
        self.table = Alphabet(data_dir).transliteration_table()
        self._lsi_to_ipa: list[tuple[str, str]] = sorted(
            self.table.get("lsi_1909_roman_to_provisional_ipa", {}).items(),
            key=lambda kv: len(kv[0]),
            reverse=True,
        )
        self._ipa_to_deva: list[tuple[str, str]] = sorted(
            self.table.get("ipa_to_provisional_devanagari", {}).items(),
            key=lambda kv: len(kv[0]),
            reverse=True,
        )

    def lsi_to_approximate_ipa(self, text: str) -> dict[str, Any]:
        """Return an *unverified heuristic* mapping from LSI 1909 Roman to IPA."""
        out = normalize_nfc(text).casefold()
        for src, tgt in self._lsi_to_ipa:
            out = out.replace(src, tgt)
        return {
            "input": text,
            "result": out,
            "status": "provisional_unverified_heuristic",
            "warning": "Heuristic mapping only; verify against audio/community speakers.",
        }

    def ipa_to_provisional_devanagari(self, ipa: str) -> dict[str, Any]:
        """Return a *provisional* Devanagari rendering from IPA (needs review)."""
        out = ipa.strip("/[]")
        for src, tgt in self._ipa_to_deva:
            out = out.replace(src, tgt)
        return {
            "input": ipa,
            "result": out,
            "status": "provisional_needs_community_review",
            "warning": "Not an established native spelling; requires community validation.",
        }
