"""Phonology module backed by PHOIBLE 2.0 inventory p1778b / RA 1778 (CC BY-SA 3.0)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..dictionary.store import default_data_dir


def load_phonology_data(path: Path | str | None = None) -> dict[str, Any]:
    """Load the PHOIBLE 2.0 Pattani (`patt1248`) phoneme inventory JSON."""
    target = Path(path) if path else default_data_dir() / "phonology_phoible.json"
    return json.loads(target.read_text(encoding="utf-8"))


def get_consonants(path: Path | str | None = None) -> list[str]:
    """Return the documented consonant phoneme symbols (38 in PHOIBLE RA 1778)."""
    data = load_phonology_data(path)
    return [seg["phoneme"] for seg in data["segments"] if seg["segment_class"] == "consonant"]


def get_vowels(path: Path | str | None = None) -> list[str]:
    """Return the documented vowel phoneme symbols (6 in PHOIBLE RA 1778)."""
    data = load_phonology_data(path)
    return [seg["phoneme"] for seg in data["segments"] if seg["segment_class"] == "vowel"]


def get_breathy_sonorants(path: Path | str | None = None) -> list[str]:
    """Return breathy-voiced sonorant consonants documented in PHOIBLE RA 1778."""
    return [p for p in get_consonants(path) if "\u0324" in p]
