"""Phase 3 tests for the 4-module beginner learning curriculum."""

from __future__ import annotations

from swangla import LearningCurriculum


def test_curriculum_modules_a_to_d() -> None:
    cur = LearningCurriculum()

    a = cur.module_a_alphabet()
    assert len(a["vowels"]) == 6
    assert len(a["consonants"]) == 38
    assert len(a["reading_exercises"]) >= 2

    b = cur.module_b_basic_vocabulary()
    assert any((x["english"] or "").casefold() == "horse" and x["headword"] == "Rang" for x in b["animals"])
    assert any(
        x["english"] == "red" and x["verification_status"] == "undocumented_needs_speaker_input"
        for x in b["colors"]
    )

    c = cur.module_c_sentence_construction()
    assert "SOV" in c["word_order"]["81A"]
    assert len(c["questions"]) == 6

    d = cur.module_d_conversation()
    assert len(d["themes"]) == 7
    assert all(t["multi_turn_dialogue_status"] == "undocumented_needs_speaker_input" for t in d["themes"])
