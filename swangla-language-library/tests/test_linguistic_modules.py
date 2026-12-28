"""Tests for phonology, grammar, morphology, and culture modules."""

from __future__ import annotations

from swangla.culture import LANGUAGE_IDENTITY, NEIGHBOURING_LANGUAGES_EXCLUDED
from swangla.grammar import get_grambank_features, get_wals_features, get_word_order_summary
from swangla.morphology import LSI_1909_NOMINAL_SUFFIXES, SOURCE_DISCREPANCIES
from swangla.phonology import get_breathy_sonorants, get_consonants, get_vowels


def test_phonology_counts() -> None:
    assert len(get_consonants()) == 38
    assert len(get_vowels()) == 6
    assert len(get_breathy_sonorants()) == 5


def test_grammar_typology_data() -> None:
    assert len(get_wals_features()) == 33
    assert len(get_grambank_features(coded_only=True)) == 172
    assert len(get_grambank_features(coded_only=False)) == 195
    wo = get_word_order_summary()
    assert "SOV" in wo["81A"]


def test_morphology_and_culture_metadata() -> None:
    assert "general_manchati_pattani" in LSI_1909_NOMINAL_SUFFIXES
    assert "chamba_lahuli" in LSI_1909_NOMINAL_SUFFIXES
    assert len(SOURCE_DISCREPANCIES) == 2
    assert LANGUAGE_IDENTITY["glottocode"] == "patt1248"
    assert any(lang["glottocode"] == "gahr1239" for lang in NEIGHBOURING_LANGUAGES_EXCLUDED)
    assert any(lang["glottocode"] == "tina1246" for lang in NEIGHBOURING_LANGUAGES_EXCLUDED)
