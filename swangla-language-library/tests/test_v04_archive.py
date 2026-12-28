"""Tests for v0.4.0 literature and cultural archive."""

from __future__ import annotations

from pathlib import Path

import pytest

from swangla.archive import ARCHIVE_CATEGORIES, ArchiveDocument, ArchiveError, CulturalArchive


def test_repository_archive_manifests_clean_and_empty() -> None:
    ca = CulturalArchive()
    st = ca.stats()
    assert len(ARCHIVE_CATEGORIES) == 8
    assert st["total_documents"] == 0


def test_archive_blocks_copyrighted_text_and_protects_privacy(tmp_path: Path) -> None:
    ca = CulturalArchive(archive_dir=tmp_path / "archive")
    ca.initialize_empty()

    with pytest.raises(ArchiveError):
        ca.add(
            ArchiveDocument(
                id="ARC-BAD-1",
                category="community_books",
                title="Protected Book",
                dialect="general_manchati_pattani",
                source_id="sharma-dd-1982",
                copyright_status="copyrighted_no_permission",
                consent_granted=False,
                language_text="Should be rejected",
            )
        )

    ca.add(
        ArchiveDocument(
            id="ARC-OK-1",
            category="oral_histories",
            title="Public Domain Excerpt",
            dialect="general_manchati_pattani",
            source_id="lsi-1909-v3p1",
            copyright_status="public_domain",
            consent_granted=False,
            contributor_attribution="Private Name",
            public_attribution_allowed=False,
            language_text="Sample public domain line.",
        )
    )
    docs = ca.load("oral_histories")
    assert len(docs) == 1
    assert docs[0].contributor_attribution == "Anonymous / unattributed"
