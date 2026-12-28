"""Tests for the swangla CLI commands."""

from __future__ import annotations

import json
from pathlib import Path

from swangla.cli import main


def test_cli_info_stats_audit_duplicates_phonology(capsys) -> None:
    assert main(["info"]) == 0
    info = json.loads(capsys.readouterr().out)
    assert info["glottocode"] == "patt1248"
    assert info["iso639_3"] == "lae"

    assert main(["stats"]) == 0
    stats = json.loads(capsys.readouterr().out)
    assert stats["total_entries"] == 147

    assert main(["audit"]) == 0
    audit = json.loads(capsys.readouterr().out)
    assert audit["ok"] is True

    assert main(["duplicates"]) == 0
    dups = json.loads(capsys.readouterr().out)
    assert dups["duplicate_ids"] == {}

    assert main(["phonology"]) == 0
    phon = json.loads(capsys.readouterr().out)
    assert phon["consonant_count"] == 38
    assert phon["vowel_count"] == 6


def test_cli_search_and_import_dry_run(capsys, tmp_path: Path) -> None:
    assert main(["search", "water"]) == 0
    hits = json.loads(capsys.readouterr().out)
    assert len(hits) == 2  # Manchati & Chamba Lahuli kept separate

    cand = tmp_path / "cand.json"
    cand.write_text(
        json.dumps(
            [
                {
                    "id": "tmp-1",
                    "headword": "Testword",
                    "original_transcription": "Testword",
                    "source_id": "lsi-1909-v3p1",
                    "source_locator": "p. 1",
                    "variety_scope": "general_manchati_pattani",
                }
            ]
        ),
        encoding="utf-8",
    )
    assert main(["import", str(cand), "--dry-run"]) == 0
    rep = json.loads(capsys.readouterr().out)
    assert rep["dry_run"] is True
    assert rep["added"] == 1
