"""Conservative rule-based candidate morphological analyzer (LSI 1909 suffixes).

IMPORTANT LIMITATION:
This analyzer matches ONLY documented surface suffixes/prefixes summarized from
Linguistic Survey of India, Vol. III, Part I (1909, pp. 454-458, 461-462).
It does NOT cover undocumented verbal stem alternations, tone, allomorphy, or
modern dialectal paradigms. Every output is tagged ``rule_based_candidate``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ..unicode_utils import normalize_nfc

_DEFAULT_PREFIXES: list[tuple[str, str]] = [
    ("tha-", "prohibitive negative imperative prefix (LSI 1909, p. 458)"),
    ("ma-", "negative prefix (LSI 1909, p. 458)"),
]

_MANCHATI_SUFFIXES: list[tuple[str, str]] = [
    ("-do-r-tsi", "ablative from demonstrative + -tsi (LSI 1909, p. 454)"),
    ("-rang", "locative/terminative singular (LSI 1909, p. 454)"),
    ("-ring", "locative/terminative singular (LSI 1909, p. 454)"),
    ("-tang", "locative/terminative plural (LSI 1909, p. 454)"),
    ("-ting", "dative/locative plural (LSI 1909, p. 454)"),
    ("-dzi", "agent/instrumental/ablative suffix (LSI 1909, p. 454)"),
    ("-tsi", "agent/instrumental/ablative suffix (LSI 1909, p. 454)"),
    ("-dze", "plural suffix after -ng (LSI 1909, p. 454)"),
    ("-zi", "agent/instrumental/ablative suffix (LSI 1909, p. 454)"),
    ("-bi", "dative singular suffix (LSI 1909, p. 454)"),
    ("-tu", "genitive plural OR imperative suffix (ambiguous; LSI pp. 454, 457)"),
    ("-re", "plural suffix after vowels (LSI 1909, p. 454)"),
    ("-de", "plural suffix after -n (LSI 1909, p. 454)"),
    ("-ga", "1SG verbal suffix (LSI 1909, p. 456)"),
    ("-na", "2SG verbal suffix (LSI 1909, p. 456)"),
    ("-ni", "1PL/2PL verbal or imperative suffix (LSI 1909, pp. 456-457)"),
    ("-u", "genitive singular OR imperative suffix (ambiguous; LSI pp. 454, 457)"),
]

_CHAMBA_LAHULI_SUFFIXES: list[tuple[str, str]] = [
    ("-doty", "ablative suffix (LSI 1909, p. 461)"),
    ("-ari", "terminative/locative suffix (LSI 1909, p. 462)"),
    ("-phi", "dative singular suffix (LSI 1909, p. 461)"),
    ("-bi", "dative singular suffix (LSI 1909, p. 461)"),
    ("-di", "dative plural suffix (LSI 1909, p. 461)"),
    ("-du", "genitive plural suffix (LSI 1909, p. 461)"),
    ("-ri", "terminative/locative suffix (LSI 1909, p. 462)"),
    ("-ts", "agent singular suffix (LSI 1909, p. 461)"),
    ("-r", "plural suffix (LSI 1909, p. 461)"),
    ("-z", "agent plural suffix (LSI 1909, p. 461)"),
]


@dataclass
class MorphAnalysis:
    """Result of matching a word form against documented affix rules."""

    token: str
    variety_scope: str
    stem_candidate: str
    prefixes: list[dict[str, str]] = field(default_factory=list)
    suffixes: list[dict[str, str]] = field(default_factory=list)
    confidence: str = "rule_based_candidate"
    limitation_note: str = (
        "Matches only documented LSI (1909) hyphenated surface affixes; "
        "does not perform full morphological parsing."
    )

    def to_dict(self) -> dict[str, Any]:
        return {
            "token": self.token,
            "variety_scope": self.variety_scope,
            "stem_candidate": self.stem_candidate,
            "prefixes": self.prefixes,
            "suffixes": self.suffixes,
            "confidence": self.confidence,
            "limitation_note": self.limitation_note,
        }


class MorphologicalAnalyzer:
    """Configurable rule-based analyzer strictly grounded in LSI (1909) notes."""

    def __init__(
        self,
        *,
        extra_suffixes: list[tuple[str, str]] | None = None,
        extra_prefixes: list[tuple[str, str]] | None = None,
    ) -> None:
        self.prefixes = list(_DEFAULT_PREFIXES) + list(extra_prefixes or [])
        self.extra_suffixes = list(extra_suffixes or [])

    def analyze(
        self,
        token: str,
        *,
        variety_scope: str = "general_manchati_pattani",
    ) -> MorphAnalysis:
        """Analyze a single token using documented affix rules for ``variety_scope``."""
        clean = normalize_nfc(token).casefold().strip()
        suffix_rules = (
            _CHAMBA_LAHULI_SUFFIXES
            if variety_scope == "chamba_lahuli"
            else _MANCHATI_SUFFIXES
        ) + self.extra_suffixes
        suffix_rules = sorted(suffix_rules, key=lambda kv: len(kv[0]), reverse=True)

        stem = clean
        matched_prefixes: list[dict[str, str]] = []
        matched_suffixes: list[dict[str, str]] = []

        for pre, gloss in self.prefixes:
            if stem.startswith(pre) and len(stem) > len(pre):
                matched_prefixes.append({"affix": pre, "gloss": gloss})
                stem = stem[len(pre) :]
                break

        for suf, gloss in suffix_rules:
            if stem.endswith(suf) and len(stem) > len(suf):
                matched_suffixes.append({"affix": suf, "gloss": gloss})
                stem = stem[: -len(suf)]
                break

        return MorphAnalysis(
            token=token,
            variety_scope=variety_scope,
            stem_candidate=stem,
            prefixes=matched_prefixes,
            suffixes=matched_suffixes,
        )
