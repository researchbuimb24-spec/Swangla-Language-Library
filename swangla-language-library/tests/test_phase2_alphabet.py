"""Phase 2 tests for alphabet, orthography, pronunciation guide, and transliteration."""

from __future__ import annotations

from swangla import Alphabet, Transliterator


def test_alphabet_matches_phoible_44_segments() -> None:
    alpha = Alphabet()
    assert len(alpha.entries()) == 44
    assert len(alpha.vowels()) == 6
    assert len(alpha.consonants()) == 38
    assert alpha.lookup("ʈ") is not None
    for item in alpha.entries():
        for field in (
            "character",
            "pronunciation",
            "ipa",
            "example_word",
            "english_meaning",
            "hindi_meaning",
            "usage_explanation",
        ):
            assert field in item


def test_orthography_and_pronunciation_guide() -> None:
    alpha = Alphabet()
    ortho = alpha.orthography()
    assert ortho["metadata"]["status"] == "no_single_standardized_native_script"
    assert len(ortho["uncertain_conventions"]) >= 3
    guide = alpha.pronunciation_guide()
    assert len(guide["sections"]) >= 5


def test_transliterator_marks_outputs_provisional() -> None:
    tr = Transliterator()
    ipa = tr.lsi_to_approximate_ipa("Ṭirā")
    assert ipa["status"] == "provisional_unverified_heuristic"
    assert "ʈ" in ipa["result"]
    deva = tr.ipa_to_provisional_devanagari(ipa["result"])
    assert deva["status"] == "provisional_needs_community_review"
    assert deva["result"]
