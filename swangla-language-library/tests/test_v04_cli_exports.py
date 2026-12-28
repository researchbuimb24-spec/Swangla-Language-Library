"""Tests for v0.4.0 researcher CLI commands and dataset exports."""

from __future__ import annotations

import json
from pathlib import Path

from swangla.cli import main


def test_v04_researcher_cli_commands(capsys, tmp_path: Path) -> None:
    assert main(["compare-dialects"]) == 0
    cmp = json.loads(capsys.readouterr().out)
    assert cmp["shared_gloss_count"] >= 50

    assert main(["phonology-report"]) == 0
    ph = json.loads(capsys.readouterr().out)
    assert ph["phoible_inventory"]["total_segments"] == 44

    assert main(["validate-sources"]) == 0
    vs = json.loads(capsys.readouterr().out)
    assert vs["ok"] is True

    assert main(["corpus-report"]) == 0
    cr = json.loads(capsys.readouterr().out)
    assert cr["corpus_stats"]["total_records"] == 34

    assert main(["archive-stats"]) == 0
    ar = json.loads(capsys.readouterr().out)
    assert ar["total_documents"] == 0

    assert main(["missing-translations"]) == 0
    mt = json.loads(capsys.readouterr().out)
    assert mt["missing_hindi_count"] == 147

    assert main(["research-search", "water"]) == 0
    rs = json.loads(capsys.readouterr().out)
    assert rs["total_hits"] >= 4

    out_csv = tmp_path / "export.csv"
    assert main(["export-dataset", str(out_csv), "--format", "csv"]) == 0
    assert out_csv.exists()
