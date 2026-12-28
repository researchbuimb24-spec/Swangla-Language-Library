"""Duplicate and near-duplicate detection for dictionary entries."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from typing import Iterable

from ..unicode_utils import normalize_search_key
from .models import DictionaryEntry


@dataclass
class DuplicateReport:
    """Structured summary of potential duplicates across a dictionary."""

    duplicate_ids: dict[str, list[str]] = field(default_factory=dict)
    duplicate_headwords_same_variety: dict[tuple[str, str], list[str]] = field(
        default_factory=dict
    )
    cross_variety_headwords: dict[str, list[tuple[str, str]]] = field(
        default_factory=dict
    )
    duplicate_english_same_variety: dict[tuple[str, str], list[str]] = field(
        default_factory=dict
    )

    @property
    def has_blocking_duplicates(self) -> bool:
        """Return True if duplicate entry IDs exist."""
        return bool(self.duplicate_ids)


def find_duplicates(entries: Iterable[DictionaryEntry]) -> DuplicateReport:
    """Analyze entries for duplicate IDs, headwords, and glosses.

    Distinct ``variety_scope`` entries sharing the same normalized headword are
    reported separately under ``cross_variety_headwords`` rather than treated
    as errors, so dialect variants remain distinct.
    """
    by_id: dict[str, list[str]] = defaultdict(list)
    by_hw_variety: dict[tuple[str, str], list[str]] = defaultdict(list)
    by_hw_all: dict[str, list[tuple[str, str]]] = defaultdict(list)
    by_en_variety: dict[tuple[str, str], list[str]] = defaultdict(list)

    for entry in entries:
        by_id[entry.id].append(entry.id)
        hw_key = normalize_search_key(entry.headword)
        if hw_key:
            by_hw_variety[(hw_key, entry.variety_scope)].append(entry.id)
            by_hw_all[hw_key].append((entry.id, entry.variety_scope))
        if entry.english:
            en_key = normalize_search_key(entry.english)
            if en_key:
                by_en_variety[(en_key, entry.variety_scope)].append(entry.id)

    cross_variety: dict[str, list[tuple[str, str]]] = {}
    for hw_key, items in by_hw_all.items():
        varieties = {v for _, v in items}
        if len(items) > 1 and len(varieties) > 1:
            cross_variety[hw_key] = items

    return DuplicateReport(
        duplicate_ids={k: v for k, v in by_id.items() if len(v) > 1},
        duplicate_headwords_same_variety={
            k: v for k, v in by_hw_variety.items() if len(v) > 1
        },
        cross_variety_headwords=cross_variety,
        duplicate_english_same_variety={
            k: v for k, v in by_en_variety.items() if len(v) > 1
        },
    )
