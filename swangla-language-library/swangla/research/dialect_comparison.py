"""Dialect comparison and word variation engine (strictly preserving separation)."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from ..dictionary import DictionaryStore
from ..unicode_utils import fold_diacritics, normalize_search_key


def _levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        curr = [i]
        for j, cb in enumerate(b, start=1):
            cost = 0 if ca == cb else 1
            curr.append(min(curr[j - 1] + 1, prev[j] + 1, prev[j - 1] + cost))
        prev = curr
    return prev[-1]


def normalized_similarity(a: str, b: str) -> float:
    """Return diacritic-folded normalized Levenshtein similarity in [0.0, 1.0]."""
    fa, fb = fold_diacritics(a), fold_diacritics(b)
    if not fa and not fb:
        return 1.0
    max_len = max(len(fa), len(fb))
    return round(1.0 - (_levenshtein(fa, fb) / max_len), 4)


class DialectComparator:
    """Compares lexical forms across documented varieties without merging them."""

    def __init__(self, dictionary_path: str | None = None) -> None:
        self.store = DictionaryStore(dictionary_path)
        self.store.load()

    def compare(
        self,
        variety_a: str = "general_manchati_pattani",
        variety_b: str = "chamba_lahuli",
    ) -> dict[str, Any]:
        """Compare two varieties by shared English gloss without merging entries."""
        map_a: dict[str, list[dict[str, str]]] = defaultdict(list)
        map_b: dict[str, list[dict[str, str]]] = defaultdict(list)

        for entry in self.store.entries:
            if not entry.english:
                continue
            gloss_key = normalize_search_key(entry.english)
            payload = {"id": entry.id, "headword": entry.headword, "english": entry.english}
            if entry.variety_scope == variety_a:
                map_a[gloss_key].append(payload)
            elif entry.variety_scope == variety_b:
                map_b[gloss_key].append(payload)

        shared_glosses = sorted(set(map_a) & set(map_b))
        identical_forms: list[dict[str, Any]] = []
        variant_pairs: list[dict[str, Any]] = []

        for g in shared_glosses:
            a_item = map_a[g][0]
            b_item = map_b[g][0]
            sim = normalized_similarity(a_item["headword"], b_item["headword"])
            pair = {
                "english": a_item["english"],
                variety_a: a_item["headword"],
                variety_b: b_item["headword"],
                "similarity": sim,
            }
            if fold_diacritics(a_item["headword"]) == fold_diacritics(b_item["headword"]):
                identical_forms.append(pair)
            else:
                variant_pairs.append(pair)

        mean_sim = (
            round(
                sum(p["similarity"] for p in identical_forms + variant_pairs)
                / len(shared_glosses),
                4,
            )
            if shared_glosses
            else 0.0
        )
        return {
            "variety_a": variety_a,
            "variety_b": variety_b,
            "total_glosses_a": len(map_a),
            "total_glosses_b": len(map_b),
            "shared_gloss_count": len(shared_glosses),
            "identical_folded_count": len(identical_forms),
            "variant_count": len(variant_pairs),
            "mean_normalized_similarity": mean_sim,
            "identical_forms": identical_forms,
            "variant_pairs": variant_pairs,
            "unique_to_a_count": len(set(map_a) - set(map_b)),
            "unique_to_b_count": len(set(map_b) - set(map_a)),
            "note": (
                "Varieties remain strictly separated; orthographic similarity is a "
                "heuristic comparison of LSI (1909) Roman transcriptions, not a "
                "genetic distance or mutual-intelligibility score."
            ),
        }
