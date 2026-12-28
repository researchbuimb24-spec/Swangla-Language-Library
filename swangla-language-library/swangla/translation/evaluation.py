"""Translation evaluation metrics for future MT research."""

from __future__ import annotations

from collections import Counter
from typing import Any

from ..nlp import Tokenizer
from ..unicode_utils import fold_diacritics


class TranslationEvaluator:
    """Computes exact match, token F1, and unigram precision against references."""

    def __init__(self) -> None:
        self._tok = Tokenizer()

    def _norm_tokens(self, text: str) -> list[str]:
        return [fold_diacritics(t) for t in self._tok.tokenize(text) if t]

    def score(self, hypothesis: str, reference: str) -> dict[str, Any]:
        hyp = self._norm_tokens(hypothesis)
        ref = self._norm_tokens(reference)
        exact = hyp == ref
        if not hyp and not ref:
            return {"exact_match": True, "precision": 1.0, "recall": 1.0, "f1": 1.0}
        if not hyp or not ref:
            return {"exact_match": False, "precision": 0.0, "recall": 0.0, "f1": 0.0}

        common = sum((Counter(hyp) & Counter(ref)).values())
        precision = common / len(hyp)
        recall = common / len(ref)
        f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
        return {
            "exact_match": exact,
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4),
        }
