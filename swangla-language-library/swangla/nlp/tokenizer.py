"""Rule-based tokenizer preserving Pattani/LSI diacritics and suffix markers."""

from __future__ import annotations

import re

# Matches Unicode letters, combining marks, digits, superscript vowels (ᵃᵉᵘ),
# optional internal hyphens (ghar-rang, do-r-tsi), and trailing apostrophe marker (tot’).
_WORD_WITH_HYPHENS = r"[\w\u0300-\u036fᵃᵉᵒᵘ]+(?:[-‐‑][\w\u0300-\u036fᵃᵉᵒᵘ]+)*[’']?"
_WORD_SPLIT_HYPHENS = r"[\w\u0300-\u036fᵃᵉᵒᵘ]+[’']?"
_PUNCT = r"[।॥.,;:!?()\[\]{}\"/\\—–-]"


class Tokenizer:
    """Configurable word tokenizer for Roman, IPA, and Devanagari Pattani text.

    Limitations:
    - Uses deterministic regex rules rather than a trained statistical model.
    - Word boundaries for clitics/suffixes (e.g., ``ghar-rang`` vs ``gharrang``)
      vary across published sources and can be toggled via ``keep_hyphens``.
    """

    def __init__(
        self,
        *,
        keep_hyphens: bool = True,
        keep_punctuation: bool = False,
    ) -> None:
        self.keep_hyphens = keep_hyphens
        self.keep_punctuation = keep_punctuation
        word_pat = _WORD_WITH_HYPHENS if keep_hyphens else _WORD_SPLIT_HYPHENS
        pat = f"({word_pat}|{_PUNCT})" if keep_punctuation else f"({word_pat})"
        self._pattern = re.compile(pat, flags=re.UNICODE)

    def tokenize(self, text: str) -> list[str]:
        """Split ``text`` into tokens according to the configured rules."""
        if not text:
            return []
        return [tok for tok in self._pattern.findall(text) if tok.strip()]
