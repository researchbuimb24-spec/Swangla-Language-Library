"""Phase 3 tests for the swangla.nlp toolkit."""

from __future__ import annotations

from swangla.nlp import (
    CorpusAnalyzer,
    MorphologicalAnalyzer,
    Normalizer,
    SearchEngine,
    SentenceSplitter,
    Tokenizer,
    TransliterationEngine,
    WordFrequencyAnalyzer,
)


def test_normalizer_and_tokenizer() -> None:
    norm = Normalizer()
    tok = Tokenizer()
    text = "  Gyiu  bā du bare ghar-rang bang-dzak’.  "
    cleaned = norm.normalize(text)
    assert cleaned == "Gyiu bā du bare ghar-rang bang-dzak’."
    tokens = tok.tokenize(cleaned)
    assert "ghar-rang" in tokens
    assert "bang-dzak’" in tokens

    split_tok = Tokenizer(keep_hyphens=False)
    assert "ghar" in split_tok.tokenize(cleaned)
    assert "rang" in split_tok.tokenize(cleaned)


def test_normalizer_diacritic_strip_and_unicode() -> None:
    n = Normalizer(strip_diacritics=True)
    assert n.normalize("Manchāṭī Paṭnī") == "manchati patni"


def test_sentence_splitter_latin_and_devanagari() -> None:
    ss = SentenceSplitter()
    sents = ss.split("Kanu min chhi? Gyiu bā ghar-rang tot’. Vol. III p. 564. नमस्ते। अगला वाक्य॥")
    assert len(sents) == 5
    assert "Vol. III p. 564." in sents[2]
    assert sents[3] == "नमस्ते।"
    assert sents[4] == "अगला वाक्य॥"


def test_word_frequency_and_corpus_analyzer() -> None:
    wf = WordFrequencyAnalyzer()
    summary = wf.summary(["Ti ti rang.", "Ti kar."])
    assert summary["total_tokens"] == 5
    assert summary["unique_types"] == 3
    assert summary["hapax_legomena"] == 2

    ca = CorpusAnalyzer()
    res = ca.analyze_records(
        [
            {"original_text": "Kanu min chhi?", "dialect": "general_manchati_pattani", "verification_status": "sourced_unverified"},
            {"original_text": "Kã ming chhi shu?", "dialect": "chamba_lahuli", "verification_status": "sourced_unverified"},
        ]
    )
    assert res["record_count"] == 2
    assert res["estimated_sentence_count"] == 2
    assert res["by_dialect"]["chamba_lahuli"] == 1


def test_morphological_analyzer_candidates_and_limits() -> None:
    ma = MorphologicalAnalyzer()
    res = ma.analyze("ghar-rang")
    assert res.confidence == "rule_based_candidate"
    assert res.stem_candidate == "ghar"
    assert res.suffixes[0]["affix"] == "-rang"

    neg = ma.analyze("tha-lha")
    assert neg.prefixes[0]["affix"] == "tha-"

    cl = ma.analyze("rha-doty", variety_scope="chamba_lahuli")
    assert cl.suffixes[0]["affix"] == "-doty"


def test_transliteration_engine_and_search_engine() -> None:
    te = TransliterationEngine()
    res = te.roman_to_devanagari("Ṭirā")
    assert res["status"] == "provisional_needs_community_review"
    assert "ʈ" in res["intermediate_ipa"]

    se = SearchEngine()
    hits = se.search_all("water")
    assert hits["total_hits"] >= 4
    manchati_only = se.search_all("water", variety_scope="general_manchati_pattani")
    assert all(x["variety_scope"] == "general_manchati_pattani" for x in manchati_only["vocabulary"])
