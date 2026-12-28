"""Tests for v0.5.0 CLI commands, quality report, and historical preservation."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from swangla.cli import main
from swangla.corpus import CorpusManager
from swangla.dictionary import DictionaryStore, default_sqlite_path


def test_v05_cli_fieldwork_review_and_quality_report(capsys, tmp_path: Path) -> None:
    fw_db = str(tmp_path / "fw.db")
    rq_db = str(tmp_path / "rq.db")

    assert main([
        "--fieldwork-db", fw_db,
        "--review-db", rq_db,
        "fieldwork-add-word", "TestEntry",
        "--variety", "swangla_specific",
        "--village", "TestVillage",
        "--consent",
    ]) == 0
    added = json.loads(capsys.readouterr().out)
    item_id = added["item_id"]

    assert main([
        "--fieldwork-db", fw_db,
        "--review-db", rq_db,
        "fieldwork-add-sentence", "Test Sentence",
        "--variety", "general_manchati_pattani",
        "--consent",
    ]) == 0
    capsys.readouterr()

    assert main(["--review-db", rq_db, "fieldwork-pending"]) == 0
    pending = json.loads(capsys.readouterr().out)
    assert len(pending) == 2

    assert main([
        "--review-db", rq_db,
        "fieldwork-review", item_id,
        "--action", "approve",
        "--reviewer", "elder-1",
        "--role", "community_elder",
        "--target-status", "community_verified",
        "--comment", "Verified.",
    ]) == 0
    capsys.readouterr()

    assert main(["--fieldwork-db", fw_db, "village-stats"]) == 0
    vs = json.loads(capsys.readouterr().out)
    assert vs["total_field_vocab"] == 1

    assert main(["--fieldwork-db", fw_db, "dialect-stats"]) == 0
    ds = json.loads(capsys.readouterr().out)
    assert ds["historical_dictionary_by_dialect"]["general_manchati_pattani"] == 88
    assert ds["historical_dictionary_by_dialect"]["chamba_lahuli"] == 59

    assert main(["--fieldwork-db", fw_db, "--review-db", rq_db, "quality-report"]) == 0
    qr = json.loads(capsys.readouterr().out)
    assert qr["historical_material"]["total_historical_entries"] == 147
    assert qr["community_fieldwork_material"]["total_new_vocab_submissions"] == 1
    assert qr["verification_summary"]["pending_reviews"] == 1

    out_json = tmp_path / "ver.json"
    assert main(["--fieldwork-db", fw_db, "export-verified", str(out_json)]) == 0
    assert out_json.exists()


def test_historical_data_and_sqlite_integrity_preserved() -> None:
    assert len(DictionaryStore().load()) == 147
    assert CorpusManager().stats()["total_records"] == 34
    conn = sqlite3.connect(str(default_sqlite_path()))
    try:
        assert conn.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert conn.execute("SELECT COUNT(*) FROM entries").fetchone()[0] == 147
    finally:
        conn.close()
