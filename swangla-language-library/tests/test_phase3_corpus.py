"""Phase 3 tests for the 9 structured corpora, dialect separation, and CSV I/O."""

from __future__ import annotations

from pathlib import Path

import pytest

from swangla.corpus import CORPUS_DATASETS, CorpusManager, CorpusRecord, CorpusValidationError


def test_repository_corpora_stats_and_separation() -> None:
    cm = CorpusManager()
    assert len(CORPUS_DATASETS) == 9
    st = cm.stats()
    assert st["total_records"] == 34
    assert st["datasets"]["historical_sentences"]["count"] == 26
    assert st["datasets"]["questions"]["count"] == 8
    assert st["datasets"]["conversations"]["count"] == 0
    assert st["datasets"]["songs"]["count"] == 0

    pattani_only = cm.load("historical_sentences", exclude_neighbours=True)
    assert len(pattani_only) == 22
    assert all(r.dialect == "general_manchati_pattani" for r in pattani_only)


def test_corpus_csv_export_import_and_validation(tmp_path: Path) -> None:
    cm = CorpusManager(corpus_dir=tmp_path / "corpus")
    rec = CorpusRecord(
        id="CRP-TEST-1",
        original_text="Ti",
        transliteration="Ti",
        translation="Water",
        source_id="lsi-1909-v3p1",
        dialect="general_manchati_pattani",
        license="Public Domain",
        verification_status="sourced_unverified",
    )
    cm.save("modern_sentences", [rec])
    csv_out = tmp_path / "export.csv"
    cm.export_csv("modern_sentences", csv_out)
    assert csv_out.exists()

    # Re-importing skips duplicate.
    res = cm.import_csv("modern_sentences", csv_out)
    assert res["added"] == 0
    assert res["skipped_duplicates"] == 1

    # Invalid dialect rejected.
    with pytest.raises(CorpusValidationError):
        CorpusRecord(
            id="BAD-1",
            original_text="x",
            transliteration="x",
            translation="x",
            source_id="lsi-1909-v3p1",
            dialect="invented_dialect",
        ).validate()
