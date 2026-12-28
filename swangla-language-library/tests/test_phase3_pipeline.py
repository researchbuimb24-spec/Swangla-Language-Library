"""Phase 3 tests for SQLite-to-SQLite acquisition pipeline and breakdown stats."""

from __future__ import annotations

from pathlib import Path

from swangla.dictionary import (
    SQLiteDictionaryStore,
    VocabRecord,
    acquisition_breakdown,
    format_swg_id,
    import_from_sqlite,
)


def test_sqlite_to_sqlite_import_and_breakdown(tmp_path: Path) -> None:
    src_db = tmp_path / "src.db"
    tgt_db = tmp_path / "tgt.db"

    with SQLiteDictionaryStore(src_db) as src:
        src.bulk_insert(
            [
                VocabRecord(
                    id=format_swg_id(1),
                    headword="Ti",
                    original_transcription="Ti",
                    english="Water",
                    source_id="lsi-1909-v3p1",
                    source_locator="p. 540, item 66",
                    verification_status="sourced_unverified",
                    variety_scope="general_manchati_pattani",
                    semantic_category="nature_environment",
                ),
                VocabRecord(
                    id=format_swg_id(2),
                    headword="Bad",
                    original_transcription="Bad",
                    source_id="sharma-dd-1982",
                    source_locator="p. 1",
                    verification_status="sourced_unverified",
                    variety_scope="general_manchati_pattani",
                ),
            ]
        )

    with SQLiteDictionaryStore(tgt_db) as tgt:
        dry = import_from_sqlite(tgt, src_db, dry_run=True)
        assert dry["added"] == 1
        assert len(dry["rejected"]) == 1
        assert tgt.count() == 0

        res = import_from_sqlite(tgt, src_db, dry_run=False)
        assert res["added"] == 1
        assert len(res["rejected"]) == 1
        assert tgt.count() == 1

        bd = acquisition_breakdown(tgt)
        assert bd["historical_sourced_entries"] == 1
        assert bd["community_verified_entries"] == 0
        assert bd["ai_suggested_entries"] == 0
