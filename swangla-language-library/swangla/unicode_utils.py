"""Unicode normalization and text-folding helpers for linguistic data.

Preserves original published transcriptions verbatim while enabling consistent
comparison, duplicate detection, and diacritic-insensitive searching.
"""

from __future__ import annotations

import re
import unicodedata

_WHITESPACE_RE = re.compile(r"\s+")


def normalize_nfc(text: str) -> str:
    """Return Unicode NFC-normalized text with collapsed outer/inner whitespace."""
    return _WHITESPACE_RE.sub(" ", unicodedata.normalize("NFC", text)).strip()


def normalize_nfd(text: str) -> str:
    """Return Unicode NFD-normalized text with collapsed whitespace."""
    return _WHITESPACE_RE.sub(" ", unicodedata.normalize("NFD", text)).strip()


def is_nfc(text: str) -> bool:
    """Return True if ``text`` is already in Unicode NFC form."""
    return unicodedata.is_normalized("NFC", text)


def fold_diacritics(text: str) -> str:
    """Strip combining marks and casefold text for fuzzy linguistic search.

    Examples:
        ``"Manchātī"`` -> ``"manchati"``
        ``"Paṭnī"`` -> ``"patni"``
    """
    nfd = unicodedata.normalize("NFD", text)
    stripped = "".join(ch for ch in nfd if unicodedata.category(ch) != "Mn")
    return _WHITESPACE_RE.sub(" ", stripped).casefold().strip()


def normalize_search_key(text: str) -> str:
    """Return a canonical lowercase key for duplicate detection and indexing."""
    key = fold_diacritics(text)
    key = re.sub(r"[-‐‑–—'’`´.,;:!?()\[\]{}\"]+", "", key)
    return _WHITESPACE_RE.sub(" ", key).strip()
