"""Tests for v0.4.0 translation research modules."""

from __future__ import annotations

from swangla.translation import (
    Aligner,
    BilingualDictionary,
    MT_MODEL_STATUS,
    TerminologyManager,
    TranslationEvaluator,
    TranslationMemory,
)


def test_bilingual_dictionary_honesty() -> None:
    assert MT_MODEL_STATUS == "no_trained_model_available"
    bd = BilingualDictionary()
    en_hits = bd.lookup_english("water")
    assert len(en_hits) == 2
    assert {h["variety_scope"] for h in en_hits} == {"general_manchati_pattani", "chamba_lahuli"}

    hi_res = bd.lookup_hindi("पानी")
    assert hi_res["matches"] == []
    assert hi_res["status"] == "missing_hindi_gloss_in_open_sources"


def test_translation_memory_and_alignment() -> None:
    tm = TranslationMemory()
    hits = tm.query("Kanu min chhi?", variety_scope="general_manchati_pattani")
    assert hits and hits[0]["score"] == 1.0
    assert hits[0]["confidence"] == "exact_match"

    al = Aligner()
    sents = al.align_sentences(variety_scope="general_manchati_pattani")
    assert len(sents) == 22
    pairs = al.align_phrase_pairs()
    assert len(pairs) >= 30


def test_evaluator_and_terminology_missing_detection() -> None:
    ev = TranslationEvaluator()
    assert ev.score("What is your name", "what is your name?")["exact_match"] is True
    partial = ev.score("What name", "What is your name")
    assert 0.0 < partial["f1"] < 1.0

    miss = TerminologyManager().missing_translations()
    assert miss["missing_english_count"] == 0
    assert miss["missing_hindi_count"] == 147
    assert miss["missing_ipa_count"] == 147
