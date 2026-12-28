"""Corpus-level quantitative analysis utilities."""

from __future__ import annotations

from collections import Counter
from typing import Any, Iterable

from .sentence_splitter import SentenceSplitter
from .word_frequency import WordFrequencyAnalyzer


class CorpusAnalyzer:
    """Computes token, sentence, dialect, and verification metrics over corpus records."""

    def __init__(self) -> None:
        self.freq = WordFrequencyAnalyzer()
        self.splitter = SentenceSplitter()

    def analyze_records(self, records: Iterable[dict[str, Any]]) -> dict[str, Any]:
        items = list(records)
        texts = [str(r.get("original_text") or r.get("native_text") or "") for r in items]
        freq_summary = self.freq.summary(texts)
        sentence_count = sum(len(self.splitter.split(t)) for t in texts if t)
        by_dialect = Counter(str(r.get("dialect") or r.get("variety_scope") or "unknown") for r in items)
        by_status = Counter(str(r.get("verification_status") or "unverified") for r in items)
        return {
            "record_count": len(items),
            "estimated_sentence_count": sentence_count,
            "by_dialect": dict(sorted(by_dialect.items())),
            "by_verification_status": dict(sorted(by_status.items())),
            **freq_summary,
        }
