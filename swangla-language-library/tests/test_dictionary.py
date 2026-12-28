"""Tests for dictionary loading, validation, and searching."""

from __future__ import annotations

import pytest

from swangla.dictionary import DictionaryEntry, DictionaryStore, EntryValidationError, search_entries


def test_load_default_dictionary() -> None:
    store = DictionaryStore()
    entries = store.load()
    assert len(entries) == 147
    assert store.get("lae-lsi-m-0001") is not None
    assert store.get("lae-lsi-m-0001").headword == "Idi"


def test_search_diacritic_insensitive() -> None:
    store = DictionaryStore()
    entries = store.load()
    hits = search_entries(entries, "tira", field="headword")
    assert any(e.headword == "Ṭirā" for e in hits)


def test_search_exact_diacritics() -> None:
    store = DictionaryStore()
    entries = store.load()
    hits = search_entries(entries, "tira", field="headword", diacritic_insensitive=False)
    assert not any(e.headword == "Ṭirā" for e in hits)


def test_search_by_variety_and_english() -> None:
    store = DictionaryStore()
    entries = store.load()
    manchati = search_entries(entries, "one", field="english", variety_scope="general_manchati_pattani")
    chamba = search_entries(entries, "one", field="english", variety_scope="chamba_lahuli")
    assert [e.headword for e in manchati] == ["Idi"]
    assert [e.headword for e in chamba] == ["Ītti"]


def test_entry_validation_requires_source_for_sourced_status() -> None:
    entry = DictionaryEntry(
        id="test-001",
        headword="Ti",
        original_transcription="Ti",
        verification_status="sourced_unverified",
        variety_scope="general_manchati_pattani",
    )
    with pytest.raises(EntryValidationError):
        entry.validate()


def test_optional_fields_not_invented_in_lsi_entries() -> None:
    store = DictionaryStore()
    entries = store.load()
    assert all(e.hindi is None for e in entries)
    assert all(e.pos is None for e in entries)
    assert all(e.ipa is None for e in entries)
    assert all(e.variety_scope != "swangla_specific" for e in entries)
