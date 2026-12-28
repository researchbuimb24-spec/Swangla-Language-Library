"""Word frequency and lexical diversity statistics."""

from __future__ import annotations

from collections import Counter
from typing import Iterable

from .normalizer import Normalizer
from .tokenizer import Tokenizer


class WordFrequencyAnalyzer:
    """Computes token frequencies, hapax legomena, and type-token ratio (TTR)."""

    def __init__(
        self,
        *,
        tokenizer: Tokenizer | None = None,
        normalizer: Normalizer | None = None,
    ) -> None:
        self.tokenizer = tokenizer or Tokenizer()
        self.normalizer = normalizer or Normalizer(fold_case=True)

    def count_texts(self, texts: Iterable[str]) -> Counter[str]:
        """Count normalized tokens across an iterable of text strings."""
        counter: Counter[str] = Counter()
        for text in texts:
            norm = self.normalizer.normalize(text)
            counter.update(self.tokenizer.tokenize(norm))
        return counter

    def most_common(self, texts: Iterable[str], n: int = 20) -> list[tuple[str, int]]:
        return self.count_texts(texts).most_common(n)

    def summary(self, texts: Iterable[str]) -> dict[str, object]:
        counts = self.count_texts(texts)
        total = sum(counts.values())
        types = len(counts)
        hapax = sum(1 for _, c in counts.items() if c == 1)
        return {
            "total_tokens": total,
            "unique_types": types,
            "hapax_legomena": hapax,
            "type_token_ratio": round(types / total, 4) if total else 0.0,
            "top_10": counts.most_common(10),
        }
