"""Sentence splitter supporting Latin and Devanagari punctuation."""

from __future__ import annotations

import re

_DEFAULT_ABBREVIATIONS = frozenset({"p", "pp", "vol", "pt", "col", "cf", "ed", "rev", "etc", "dr", "mr", "st"})
_BOUNDARY_RE = re.compile(r"([.!?।॥]+)\s+")


class SentenceSplitter:
    """Rule-based sentence segmenter for multilingual Pattani/linguistic texts.

    Limitations:
    - Relies on explicit punctuation delimiters; unpunctuated oral transcripts
      cannot be segmented reliably without prosodic/speaker markup.
    """

    def __init__(self, abbreviations: frozenset[str] | set[str] | None = None) -> None:
        self.abbreviations = {
            a.casefold().rstrip(".") for a in (abbreviations or _DEFAULT_ABBREVIATIONS)
        }

    def split(self, text: str) -> list[str]:
        """Return a list of trimmed sentences from ``text``."""
        if not text or not text.strip():
            return []

        parts: list[str] = []
        start = 0
        for match in _BOUNDARY_RE.finditer(text):
            punct = match.group(1)
            candidate = text[start : match.start()].strip()
            if punct == "." and candidate:
                last_word = candidate.split()[-1].casefold().rstrip(".")
                if last_word in self.abbreviations:
                    continue
            sentence = text[start : match.end()].strip()
            if sentence:
                parts.append(sentence)
            start = match.end()

        tail = text[start:].strip()
        if tail:
            parts.append(tail)
        return parts
