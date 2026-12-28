"""Tests for dictionary audit and statistics."""

from __future__ import annotations

from swangla.dictionary import DictionaryEntry, DictionaryStore, audit_dictionary, compute_stats


def test_repository_dictionary_passes_audit_without_errors() -> None:
    entries = DictionaryStore().load()
    result = audit_dictionary(entries)
    assert result.ok, f"Unexpected errors: {result.errors}"
    assert result.stats["total_entries"] == 147
    assert result.stats["general_manchati_pattani_count"] == 88
    assert result.stats["chamba_lahuli_count"] == 59
    assert result.stats["swangla_specific_count"] == 0
    assert result.stats["by_verification_status"]["sourced_unverified"] == 147


def test_audit_flags_ai_suggested_and_non_redistributable_source() -> None:
    bad_entries = [
        DictionaryEntry(
            id="x-1",
            headword="Foo",
            original_transcription="Foo",
            verification_status="ai_suggested",
            variety_scope="unknown",
        ),
        DictionaryEntry(
            id="x-2",
            headword="Bar",
            original_transcription="Bar",
            source_id="sharma-dd-1982",
            source_locator="p. 1",
            verification_status="sourced_unverified",
            variety_scope="general_manchati_pattani",
        ),
    ]
    result = audit_dictionary(bad_entries)
    assert not result.ok
    assert any("ai_suggested" in err for err in result.errors)
    assert any("non-redistributable" in err for err in result.errors)


def test_compute_stats_handles_empty() -> None:
    stats = compute_stats([])
    assert stats["total_entries"] == 0
    assert stats["by_verification_status"]["ai_suggested"] == 0
