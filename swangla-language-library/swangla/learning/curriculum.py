"""Complete 4-module beginner learning curriculum (Modules A–D)."""

from __future__ import annotations

from typing import Any

from ..alphabet import Alphabet
from ..dictionary import DictionaryStore, search_entries
from ..grammar import Grammar
from ..sentences import Phrases, Questions, Sentences
from .foundation import Learner


class LearningCurriculum:
    """Structured curriculum grounded exclusively in verified/sourced material.

    Every language example carries source and verification metadata; missing
    sections are flagged ``undocumented_needs_speaker_input``.
    """

    def __init__(self) -> None:
        self.alphabet = Alphabet()
        self.learner = Learner()
        self.grammar = Grammar()
        self.sentences = Sentences()
        self.questions = Questions()
        self.phrases = Phrases()
        self.store = DictionaryStore()
        self.store.load()

    def module_a_alphabet(self) -> dict[str, Any]:
        """Module A: Vowels, consonants, sound recognition, and reading exercises."""
        exercises = [
            {
                "prompt": "Read and distinguish dental 't' vs retroflex 'ṭ' in LSI (1909) Romanization.",
                "items": [
                    {"form": "Ti", "meaning": "Water", "source_locator": "LSI 1909, p. 540, item 66", "verification_status": "sourced_unverified"},
                    {"form": "Ṭirā", "meaning": "Eye", "source_locator": "LSI 1909, p. 536, item 35", "verification_status": "sourced_unverified"},
                ],
            },
            {
                "prompt": "Notice breathy-voiced sonorant spellings (rh, lh) in LSI (1909).",
                "items": [
                    {"form": "Rhing", "meaning": "Sister", "source_locator": "LSI 1909, p. 536, item 50", "verification_status": "sourced_unverified"},
                    {"form": "Lhangpa", "meaning": "Duck", "source_locator": "LSI 1909, p. 540, item 73", "verification_status": "sourced_unverified"},
                ],
            },
        ]
        return {
            "module": "A — Alphabet & Sound System",
            "vowels": self.alphabet.vowels(),
            "consonants": self.alphabet.consonants(),
            "orthography_status": self.alphabet.orthography()["metadata"]["status"],
            "devanagari_note": (
                "No single standardized native Devanagari orthography exists; "
                "provisional mappings require Swangla community confirmation."
            ),
            "reading_exercises": exercises,
        }

    def module_b_basic_vocabulary(self) -> dict[str, Any]:
        """Module B: Core topics (greetings, family, numbers, colors, animals, food, nature, objects)."""
        def _pick(english_terms: list[str]) -> list[dict[str, Any]]:
            found: list[dict[str, Any]] = []
            for term in english_terms:
                hits = [
                    e
                    for e in search_entries(
                        self.store.entries,
                        term,
                        field="english",
                        variety_scope="general_manchati_pattani",
                    )
                    if (e.english or "").casefold() == term.casefold()
                ]
                if hits:
                    found.append(hits[0].to_dict())
                else:
                    found.append(
                        {
                            "english": term,
                            "headword": None,
                            "verification_status": "undocumented_needs_speaker_input",
                        }
                    )
            return found

        return {
            "module": "B — Basic Vocabulary",
            "greetings": self.learner.level1_basic_words()[:6],
            "family": self.learner.level3_family_and_people()["vocabulary"],
            "numbers": self.learner.level2_numbers(),
            "colors": _pick(["white", "black", "red", "blue", "green", "yellow"]),
            "animals": _pick(["horse", "cow", "dog", "cat", "cock", "duck", "ass", "camel", "bird"]),
            "food": _pick(["bread", "rice", "milk", "tea", "salt"]),
            "nature": _pick(["sun", "moon", "star", "fire", "water"]),
            "everyday_objects": _pick(["house", "iron", "gold", "silver"]),
            "note": "Only LSI-attested 'tshangsi' ('white', p. 564 item 226) appears in prose; other color/food terms need verified sources.",
        }

    def module_c_sentence_construction(self) -> dict[str, Any]:
        """Module C: SOV, positive, negative, questions, commands, and tense expressions."""
        return {
            "module": "C — Sentence Construction",
            "word_order": self.grammar.word_order(),
            "basic_formation": self.grammar.get_topic("sentence_structure"),
            "positive_sentences": self.sentences.filter(
                category="daily_activities", variety_scope="general_manchati_pattani"
            )[:4],
            "negative_sentences": self.grammar.get_topic("negation"),
            "questions": self.questions.filter(variety_scope="general_manchati_pattani"),
            "commands": self.grammar.get_topic("imperatives"),
            "tense_expressions": self.grammar.get_topic("tense"),
        }

    def module_d_conversation(self) -> dict[str, Any]:
        """Module D: Functional themes linking real LSI items and flagging missing dialogues."""
        def _theme(label: str, cat: str | None) -> dict[str, Any]:
            items = (
                self.sentences.filter(category=cat, variety_scope="general_manchati_pattani")
                if cat
                else []
            )
            return {
                "theme": label,
                "single_turn_examples": items,
                "multi_turn_dialogue_status": "undocumented_needs_speaker_input",
            }

        return {
            "module": "D — Conversation",
            "themes": [
                _theme("introducing_yourself", "introducing_yourself"),
                _theme("family_conversations", "talking_about_family"),
                _theme("school_conversations", None),
                _theme("shopping", "buying_something"),
                _theme("travelling", "asking_for_directions"),
                _theme("asking_for_help", None),
                _theme("daily_activities", "daily_activities"),
            ],
        }
