"""Phase 2 tests for 400K-ready SQLite + FTS5 backend, categories, and bulk import."""

from __future__ import annotations

import json
import time
from pathlib import Path

import pytest

from swangla.dictionary import (
    EntryValidationError,
    SEMANTIC_CATEGORIES,
    SQLiteDictionaryStore,
    VOCABULARY_TARGET,
    VocabRecord,
    format_swg_id,
)


def test_semantic_categories_and_id_formatting() -> None:
    assert VOCABULARY_TARGET == 400_000
    assert len(SEMANTIC_CATEGORIES) == 34
    assert format_swg_id(1) == "SWG-000001"
    assert format_swg_id(400000) == "SWG-400000"
    with pytest.raises(ValueError):
        format_swg_id(0)


def test_vocab_record_rejects_unknown_category() -> None:
    with pytest.raises(EntryValidationError):
        VocabRecord.from_dict(
            {
                "id": "SWG-000001",
                "headword": "Ti",
                "original_transcription": "Ti",
                "source_id": "lsi-1909-v3p1",
                "source_locator": "p. 540",
                "verification_status": "sourced_unverified",
                "variety_scope": "general_manchati_pattani",
                "semantic_category": "made_up_category",
            }
        )


def test_sqlite_sync_from_json_and_fts_search(tmp_path: Path) -> None:
    db_path = tmp_path / "test.db"
    with SQLiteDictionaryStore(db_path) as db:
        res = db.sync_from_json()
        assert res["added"] == 147
        assert db.count() == 147
        assert db.find_duplicates() == {}

        hits = db.search("tira", variety_scope="general_manchati_pattani")
        assert len(hits) == 1
        assert hits[0].headword == "Ṭirā"

        rep = db.progress_report()
        assert rep["target_entries"] == 400_000
        assert rep["total_entries"] == 147
        assert rep["by_verification_status"]["sourced_unverified"] == 147
        assert rep["by_verification_status"]["ai_suggested"] == 0
        assert rep["by_verification_status"]["community_verified"] == 0


def test_sqlite_bulk_import_policy_and_dry_run(tmp_path: Path) -> None:
    db_path = tmp_path / "bulk.db"
    csv_path = tmp_path / "cand.csv"
    csv_path.write_text(
        "id,headword,original_transcription,english,source_id,source_locator,variety_scope,semantic_category,verification_status\n"
        "SWG-000001,Ti,Ti,Water,lsi-1909-v3p1,p. 540,general_manchati_pattani,nature_environment,sourced_unverified\n"
        "SWG-000002,Bad1,Bad1,X,sharma-dd-1982,p. 1,general_manchati_pattani,basic_everyday,sourced_unverified\n"
        "SWG-000003,Bad2,Bad2,Y,,,unknown,basic_everyday,ai_suggested\n",
        encoding="utf-8",
    )
    with SQLiteDictionaryStore(db_path) as db:
        dry = db.bulk_import_file(csv_path, dry_run=True)
        assert dry["dry_run"] is True
        assert dry["added"] == 1
        assert len(dry["rejected"]) == 2
        assert db.count() == 0

        real = db.bulk_import_file(csv_path, dry_run=False)
        assert real["added"] == 1
        assert len(real["rejected"]) == 2
        assert db.count() == 1


def test_sqlite_batch_scale_10000_records(tmp_path: Path) -> None:
    """Verify transactional batching and FTS5 indexing on 10K synthetic tmp records."""
    db_path = tmp_path / "scale.db"
    records = (
        VocabRecord(
            id=format_swg_id(i),
            headword=f"testword{i}",
            original_transcription=f"testword{i}",
            english=f"concept {i}",
            semantic_category="basic_everyday" if i % 2 == 0 else "science_technology",
            source_id="lsi-1909-v3p1",
            source_locator=f"synthetic-bench-{i}",
            verification_status="unverified",
            variety_scope="unknown",
        )
        for i in range(1, 10_001)
    )
    t0 = time.perf_counter()
    with SQLiteDictionaryStore(db_path) as db:
        res = db.bulk_insert(records, batch_size=5000)
        elapsed = time.perf_counter() - t0
        assert res["added"] == 10_000
        assert db.count() == 10_000
        hits = db.search("testword9999", semantic_category="science_technology")
        assert len(hits) == 1
        assert elapsed < 30.0
