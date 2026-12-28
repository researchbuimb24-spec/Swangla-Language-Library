"""Tests for v0.4.0 advanced linguistic research modules."""

from __future__ import annotations

from pathlib import Path

import pytest

from swangla.research import (
    DialectComparator,
    MorphologicalRuleRegistry,
    MorphologyRule,
    PhonologicalPatternAnalyzer,
    ResearchSuite,
    normalized_similarity,
)


def test_dialect_comparator_keeps_varieties_separate() -> None:
    assert normalized_similarity("Ti", "Ti") == 1.0
    assert 0.0 < normalized_similarity("Ṭirā", "Ṭir") < 1.0

    cmp = DialectComparator().compare("general_manchati_pattani", "chamba_lahuli")
    assert cmp["shared_gloss_count"] >= 50
    assert cmp["identical_folded_count"] >= 15
    assert cmp["variant_count"] >= 30
    assert 0.0 < cmp["mean_normalized_similarity"] <= 1.0
    assert any(p["english"] == "One" for p in cmp["variant_pairs"])


def test_phonological_pattern_analyzer() -> None:
    rep = PhonologicalPatternAnalyzer().report()
    assert rep["phoible_inventory"]["total_segments"] == 44
    assert len(rep["phoible_inventory"]["breathy_sonorants"]) == 5
    assert rep["lsi_orthography_stats"]["entries_analyzed"] == 147


def test_morphology_rule_registry(tmp_path: Path) -> None:
    reg = MorphologicalRuleRegistry()
    assert len(reg.list(variety_scope="general_manchati_pattani")) >= 6
    assert len(reg.list(variety_scope="chamba_lahuli")) >= 3

    custom = MorphologyRule(
        rule_id="TEST-001",
        affix_type="suffix",
        form="-test",
        gloss="unit test rule",
        variety_scope="swangla_specific",
        source_id="test-src",
        source_locator="test",
    )
    reg.add(custom)
    with pytest.raises(ValueError):
        reg.add(custom)
    out = reg.export_json(tmp_path / "rules.json")
    assert out.exists()


def test_research_suite_validation_and_exports(tmp_path: Path) -> None:
    rs = ResearchSuite()
    val = rs.validate_sources()
    assert val["ok"] is True
    assert val["missing_source_entries"] == []
    assert val["non_redistributable_entries"] == []
    assert len(val["cross_source_discrepancies"]) == 2

    hist = rs.historical_vs_modern()
    assert hist["historical_sourced_entries"] == 147
    assert hist["modern_sourced_entries"] == 0

    sr = rs.sentence_structure_report()
    assert sr["sentence_count"] == 26
    assert sr["mean_tokens"] > 0

    j_out = rs.export_dictionary(tmp_path / "dict.json", fmt="json")
    c_out = rs.export_dictionary(tmp_path / "dict.csv", fmt="csv")
    assert j_out.exists() and c_out.exists()
