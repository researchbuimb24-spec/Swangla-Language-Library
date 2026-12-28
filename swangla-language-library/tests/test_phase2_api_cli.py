"""Phase 2 tests for the top-level Dictionary facade and new CLI commands."""

from __future__ import annotations

import json

from swangla import Dictionary
from swangla.cli import main


def test_dictionary_facade() -> None:
    d = Dictionary()
    assert len(d) == 147
    assert len(d.categories()) == 34
    assert d.audit().ok is True
    assert len(d.search("water")) == 2
    rep = d.progress_report()
    assert rep["total_entries"] == 147
    assert rep["target_entries"] == 400_000


def test_phase2_cli_commands(capsys) -> None:
    assert main(["categories"]) == 0
    assert len(json.loads(capsys.readouterr().out)) == 34

    assert main(["alphabet"]) == 0
    alpha = json.loads(capsys.readouterr().out)
    assert alpha["vowels"] == 6
    assert alpha["consonants"] == 38

    assert main(["grammar", "cases"]) == 0
    cases = json.loads(capsys.readouterr().out)
    assert "cases" in cases

    assert main(["learn", "--level", "2"]) == 0
    lvl2 = json.loads(capsys.readouterr().out)
    assert len(lvl2["documented_cardinals"]) == 13

    assert main(["sentences"]) == 0
    assert len(json.loads(capsys.readouterr().out)) == 26

    assert main(["questions"]) == 0
    assert len(json.loads(capsys.readouterr().out)) == 8

    assert main(["phrases"]) == 0
    assert len(json.loads(capsys.readouterr().out)) == 8

    assert main(["progress"]) == 0
    prog = json.loads(capsys.readouterr().out)
    assert prog["target_entries"] == 400_000
    assert prog["total_entries"] == 147
