"""Tests for importing, backups, duplicate skipping, and licensing enforcement."""

from __future__ import annotations

import json
from pathlib import Path

from swangla.dictionary import DictionaryStore, import_entries


def test_import_json_creates_backup_and_defaults_status(tmp_path: Path) -> None:
    dict_path = tmp_path / "dictionary.json"
    dict_path.write_text(json.dumps({"metadata": {}, "entries": []}), encoding="utf-8")

    candidate = tmp_path / "candidates.json"
    candidate.write_text(
        json.dumps(
            [
                {
                    "id": "lae-test-0001",
                    "headword": "Ti",
                    "original_transcription": "Ti",
                    "english": "Water",
                    "source_id": "lsi-1909-v3p1",
                    "source_locator": "Vol. III, Part I, p. 540, item 66",
                    "variety_scope": "general_manchati_pattani",
                }
            ]
        ),
        encoding="utf-8",
    )

    store = DictionaryStore(dictionary_path=dict_path, backup_dir=tmp_path / "backups")
    store.load()
    report = import_entries(store, candidate)
    assert report.added == 1
    assert report.skipped_duplicates == 0
    assert not report.rejected
    assert report.backup_path is not None and report.backup_path.exists()
    assert store.get("lae-test-0001").verification_status == "sourced_unverified"

    # Re-import skips duplicate.
    report2 = import_entries(store, candidate)
    assert report2.added == 0
    assert report2.skipped_duplicates == 1


def test_import_csv_dry_run_does_not_modify_file(tmp_path: Path) -> None:
    dict_path = tmp_path / "dictionary.json"
    dict_path.write_text(json.dumps({"metadata": {}, "entries": []}), encoding="utf-8")
    csv_path = tmp_path / "candidates.csv"
    csv_path.write_text(
        "id,headword,original_transcription,english,source_id,source_locator,variety_scope,variants\n"
        "lae-csv-0001,Idi,Idi,One,lsi-1909-v3p1,\"p. 532, item 1\",general_manchati_pattani,\n",
        encoding="utf-8",
    )

    store = DictionaryStore(dictionary_path=dict_path, backup_dir=tmp_path / "backups")
    store.load()
    report = import_entries(store, csv_path, dry_run=True)
    assert report.dry_run is True
    assert report.added == 1
    assert report.backup_path is None
    assert len(DictionaryStore(dict_path).load()) == 0


def test_import_rejects_non_redistributable_and_ai_suggested(tmp_path: Path) -> None:
    dict_path = tmp_path / "dictionary.json"
    dict_path.write_text(json.dumps({"metadata": {}, "entries": []}), encoding="utf-8")
    candidate = tmp_path / "bad.json"
    candidate.write_text(
        json.dumps(
            [
                {
                    "id": "bad-copy-1",
                    "headword": "Example",
                    "original_transcription": "Example",
                    "source_id": "sharma-dd-1982",
                    "source_locator": "p. 10",
                    "variety_scope": "general_manchati_pattani",
                },
                {
                    "id": "bad-ai-1",
                    "headword": "Fake",
                    "original_transcription": "Fake",
                    "verification_status": "ai_suggested",
                    "variety_scope": "unknown",
                },
                {
                    "id": "bad-promo-1",
                    "headword": "Auto",
                    "original_transcription": "Auto",
                    "source_id": "lsi-1909-v3p1",
                    "source_locator": "p. 1",
                    "verification_status": "documented",
                    "variety_scope": "general_manchati_pattani",
                },
            ]
        ),
        encoding="utf-8",
    )
    store = DictionaryStore(dictionary_path=dict_path, backup_dir=tmp_path / "backups")
    store.load()
    report = import_entries(store, candidate)
    assert report.added == 0
    assert len(report.rejected) == 3
