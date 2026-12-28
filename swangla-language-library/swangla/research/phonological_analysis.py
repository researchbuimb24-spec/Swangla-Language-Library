"""Phonological pattern analysis distinguishing PHOIBLE phonemes from LSI orthography."""

from __future__ import annotations

from collections import Counter
from typing import Any

from ..dictionary import DictionaryStore
from ..phonology import get_breathy_sonorants, get_consonants, get_vowels


class PhonologicalPatternAnalyzer:
    """Reports inventory features and orthographic character distributions."""

    def __init__(self, dictionary_path: str | None = None) -> None:
        self.store = DictionaryStore(dictionary_path)
        self.store.load()

    def report(self, *, variety_scope: str | None = None) -> dict[str, Any]:
        consonants = get_consonants()
        vowels = get_vowels()
        breathy = get_breathy_sonorants()
        aspirated = [c for c in consonants if "ʰ" in c]
        retroflex = [c for c in consonants if c in {"ʈ", "ʈʰ", "ɖ", "ɳ", "ɽ", "ɽ̤", "ʂ", "ɭ"}]

        entries = [
            e
            for e in self.store.entries
            if (variety_scope is None or e.variety_scope == variety_scope)
        ]
        char_counts: Counter[str] = Counter()
        initial_counts: Counter[str] = Counter()
        for e in entries:
            hw = e.headword.casefold()
            for ch in hw:
                if ch not in {" ", "-", "’", "'"}:
                    char_counts[ch] += 1
            if hw:
                initial_counts[hw[0]] += 1

        return {
            "phoible_inventory": {
                "source_id": "phoible-2.0-ra1778",
                "license": "CC BY-SA 3.0 Unported",
                "total_segments": len(consonants) + len(vowels),
                "consonants": len(consonants),
                "vowels": len(vowels),
                "breathy_sonorants": breathy,
                "aspirated_consonants": aspirated,
                "retroflex_consonants": retroflex,
            },
            "lsi_orthography_stats": {
                "variety_filter": variety_scope or "all_varieties",
                "entries_analyzed": len(entries),
                "top_15_characters": char_counts.most_common(15),
                "top_10_word_initials": initial_counts.most_common(10),
                "warning": (
                    "Character frequencies reflect LSI (1909) colonial Roman spelling, "
                    "NOT phonemic frequencies from audio recordings."
                ),
            },
        }
