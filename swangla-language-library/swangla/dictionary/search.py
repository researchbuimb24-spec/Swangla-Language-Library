"""Search and filtering routines for dictionary entries."""

from __future__ import annotations

from typing import Iterable

from ..unicode_utils import fold_diacritics, normalize_nfc
from .models import DictionaryEntry


def search_entries(
    entries: Iterable[DictionaryEntry],
    query: str = "",
    *,
    field: str = "all",
    source_id: str | None = None,
    verification_status: str | None = None,
    variety_scope: str | None = None,
    pos: str | None = None,
    diacritic_insensitive: bool = True,
) -> list[DictionaryEntry]:
    """Search dictionary entries using Unicode-aware matching and filters."""
    if diacritic_insensitive:
        needle = fold_diacritics(query)
        norm = fold_diacritics
    else:
        needle = normalize_nfc(query).casefold()
        norm = lambda text: normalize_nfc(text).casefold()

    results: list[DictionaryEntry] = []
    for entry in entries:
        if source_id and entry.source_id != source_id:
            continue
        if verification_status and entry.verification_status != verification_status:
            continue
        if variety_scope and entry.variety_scope != variety_scope:
            continue
        if pos and (entry.pos or "").casefold() != pos.casefold():
            continue

        if not needle:
            results.append(entry)
            continue

        haystacks: list[str]
        if field == "headword":
            haystacks = [entry.headword, entry.original_transcription, *entry.variants]
        elif field == "english":
            haystacks = [entry.english or ""]
        elif field == "hindi":
            haystacks = [entry.hindi or ""]
        elif field == "ipa":
            haystacks = [entry.ipa or ""]
        elif field == "notes":
            haystacks = [entry.dialect_notes]
        else:
            haystacks = [
                entry.id,
                entry.headword,
                entry.original_transcription,
                entry.english or "",
                entry.hindi or "",
                entry.ipa or "",
                entry.dialect_notes,
                *entry.variants,
            ]

        if any(needle in norm(h) for h in haystacks if h):
            results.append(entry)

    return results
