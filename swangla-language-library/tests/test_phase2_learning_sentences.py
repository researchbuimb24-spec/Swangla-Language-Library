"""Phase 2 tests for learning foundation, sentences, and grammar topics."""

from __future__ import annotations

from swangla import Conversations, Grammar, Learner, Phrases, Proverbs, Questions, Sentences


def test_learning_levels_honest_and_sourced() -> None:
    learner = Learner()
    lvl1 = {item["concept"]: item for item in learner.level1_basic_words()}
    assert lvl1["yes"]["form"] == "Hvoi"
    assert lvl1["what"]["form"] == "Chhi"
    assert lvl1["good_morning"]["form"] is None
    assert lvl1["good_morning"]["status"] == "undocumented_needs_community_input"

    lvl2 = learner.level2_numbers()
    assert len(lvl2["documented_cardinals"]) == 13
    assert lvl2["undocumented_ranges"]

    lvl3 = learner.level3_family_and_people()
    assert any(v["concept"] == "father" and v["form"] == "Bā" for v in lvl3["vocabulary"])
    assert any(v["concept"] == "grandfather" and v["form"] is None for v in lvl3["vocabulary"])
    assert len(lvl3["sentences"]) >= 3

    lvl4 = learner.level4_sentences()
    assert len(lvl4["sentences"]) == 26
    assert "going_to_school" in lvl4["pending_community_topics"]


def test_sentence_corpora_and_empty_community_schemas() -> None:
    assert Sentences().count() == 26
    assert len(Sentences().filter(variety_scope="general_manchati_pattani")) == 22
    assert len(Sentences().filter(variety_scope="chamba_lahuli")) == 4
    assert Questions().count() == 8
    assert Phrases().count() == 8
    assert Conversations().count() == 0
    assert Proverbs().count() == 0
    assert any("Kanu min chhi?" in s["native_text"] for s in Sentences().search("name"))


def test_grammar_covers_all_19_topics_and_discrepancies() -> None:
    g = Grammar()
    topics = g.topics()
    assert len(topics) == 19
    for expected in (
        "nouns",
        "pronouns",
        "verbs",
        "adjectives",
        "adverbs",
        "gender",
        "number",
        "cases",
        "tense",
        "aspect",
        "mood",
        "negation",
        "question_formation",
        "word_order",
        "sentence_structure",
        "postpositions",
        "agreement",
        "possession",
        "imperatives",
    ):
        assert g.get_topic(expected) is not None
    assert len(g.discrepancies()) == 2
