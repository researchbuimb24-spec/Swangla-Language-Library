"""Tests for duplicate detection and cross-variety separation."""

from __future__ import annotations

from swangla.dictionary import DictionaryEntry, DictionaryStore, find_duplicates


def test_no_blocking_duplicates_in_repository_dictionary() -> None:
    store = DictionaryStore()
    report = find_duplicates(store.load())
    assert not report.has_blocking_duplicates
    assert not report.duplicate_headwords_same_variety
    # Shared cognates like 'Ti' (water) and 'Bā' (father) exist across distinct dialects.
    assert "ti" in report.cross_variety_headwords
    assert "ba" in report.cross_variety_headwords


def test_detects_duplicate_ids_and_same_variety_headwords() -> None:
    entries = [
        DictionaryEntry(
            id="dup-1",
            headword="Ti",
            original_transcription="Ti",
            english="Water",
            source_id="lsi-1909-v3p1",
            source_locator="p. 540, item 66",
            verification_status="sourced_unverified",
            variety_scope="general_manchati_pattani",
        ),
        DictionaryEntry(
            id="dup-1",
            headword="ti",
            original_transcription="ti",
            english="Water",
            source_id="lsi-1909-v3p1",
            source_locator="p. 540, item 66",
            verification_status="sourced_unverified",
            variety_scope="general_manchati_pattani",
        ),
    ]
    report = find_duplicates(entries)
    assert report.has_blocking_duplicates
    assert "dup-1" in report.duplicate_ids
    assert ("ti", "general_manchati_pattani") in report.duplicate_headwords_same_variety
