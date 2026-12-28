"""Configurable Unicode and orthographic normalizer for Pattani / Manchad text."""

from __future__ import annotations

import re
import unicodedata

from ..unicode_utils import fold_diacritics

_WS_RE = re.compile(r"\s+")
_QUOTES_MAP = str.maketrans(
    {
        "\u2018": "'",
        "\u2019": "’",  # Preserve historical half-pronounced final marker by default
        "\u201c": '"',
        "\u201d": '"',
        "\u00a0": " ",
    }
)


class Normalizer:
    """Normalize Swangla / Pattani text safely without erasing meaningful markers.

    Limitations:
    - Does not resolve dialectal spelling differences or standardize informal
      Devanagari spellings (no single standardized native orthography exists).
    """

    def __init__(
        self,
        *,
        form: str = "NFC",
        preserve_historical: bool = True,
        fold_case: bool = False,
        strip_diacritics: bool = False,
    ) -> None:
        if form not in {"NFC", "NFD", "NFKC", "NFKD"}:
            raise ValueError(f"Unsupported Unicode normalization form: {form}")
        self.form = form
        self.preserve_historical = preserve_historical
        self.fold_case = fold_case
        self.strip_diacritics = strip_diacritics

    def normalize(self, text: str) -> str:
        """Apply configured normalization steps to ``text``."""
        if not text:
            return ""
        out = text.translate(_QUOTES_MAP)
        if not self.preserve_historical:
            out = out.replace("’", "'")
        out = unicodedata.normalize(self.form, out)
        if self.strip_diacritics:
            out = fold_diacritics(out)
        elif self.fold_case:
            out = out.casefold()
        return _WS_RE.sub(" ", out).strip()
