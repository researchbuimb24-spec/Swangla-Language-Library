"""Tests for verification status transition rules."""

from __future__ import annotations

import pytest

from swangla.dictionary import DictionaryEntry, VerificationError, transition_status


def test_ai_suggested_cannot_promote_directly_to_documented_or_verified() -> None:
    entry = DictionaryEntry(
        id="ai-1",
        headword="Sample",
        original_transcription="Sample",
        verification_status="ai_suggested",
        variety_scope="unknown",
    )
    with pytest.raises(VerificationError):
        transition_status(
            entry,
            "documented",
            reviewer="human",
            source_id="lsi-1909-v3p1",
            source_locator="p. 532",
        )
    with pytest.raises(VerificationError):
        transition_status(
            entry,
            "community_verified",
            reviewer="elder",
            source_id="lsi-1909-v3p1",
            source_locator="p. 532",
        )


def test_ai_suggested_requires_manual_review_and_source_to_advance() -> None:
    entry = DictionaryEntry(
        id="ai-2",
        headword="Ti",
        original_transcription="Ti",
        verification_status="ai_suggested",
        variety_scope="general_manchati_pattani",
    )
    with pytest.raises(VerificationError):
        transition_status(entry, "sourced_unverified", source_id="lsi-1909-v3p1", source_locator="p. 540")

    transition_status(
        entry,
        "sourced_unverified",
        source_id="lsi-1909-v3p1",
        source_locator="p. 540, item 66",
        allow_manual_review=True,
    )
    assert entry.verification_status == "sourced_unverified"

    with pytest.raises(VerificationError):
        transition_status(entry, "documented")  # missing reviewer

    transition_status(entry, "documented", reviewer="Linguist A")
    assert entry.verification_status == "documented"
    assert entry.verified_by == "Linguist A"
