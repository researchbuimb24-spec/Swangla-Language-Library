"""Structured 4-level language-learning foundation backed only by verified sources."""

from __future__ import annotations

from typing import Any

from ..sentences.corpus import Sentences


class Learner:
    """Beginner-friendly learning API with strict anti-fabrication honesty.

    Items absent from public-domain / open-license sources are explicitly
    returned with ``status="undocumented_needs_community_input"`` and
    ``value=None`` rather than invented translations.
    """

    def __init__(self) -> None:
        self._sentences = Sentences()

    def level1_basic_words(self) -> list[dict[str, Any]]:
        """Level 1: greetings, politeness, yes/no, and core question words."""
        return [
            {"concept": "greetings", "form": None, "status": "undocumented_needs_community_input", "source_id": None, "source_locator": None},
            {"concept": "good_morning", "form": None, "status": "undocumented_needs_community_input", "source_id": None, "source_locator": None},
            {"concept": "good_evening", "form": None, "status": "undocumented_needs_community_input", "source_id": None, "source_locator": None},
            {"concept": "goodbye", "form": None, "status": "undocumented_needs_community_input", "source_id": None, "source_locator": None},
            {"concept": "thank_you", "form": None, "status": "undocumented_needs_community_input", "source_id": None, "source_locator": None},
            {"concept": "please", "form": None, "status": "undocumented_needs_community_input", "source_id": None, "source_locator": None},
            {"concept": "yes", "form": "Hvoi", "status": "sourced_unverified", "variety_scope": "general_manchati_pattani", "source_id": "lsi-1909-v3p1", "source_locator": "Vol. III, Part I, p. 544, item 98"},
            {"concept": "no", "form": "Ma shut’", "status": "sourced_unverified", "variety_scope": "general_manchati_pattani", "source_id": "lsi-1909-v3p1", "source_locator": "Vol. III, Part I, p. 544, item 99"},
            {"concept": "sorry", "form": None, "status": "undocumented_needs_community_input", "source_id": None, "source_locator": None},
            {"concept": "welcome", "form": None, "status": "undocumented_needs_community_input", "source_id": None, "source_locator": None},
            {"concept": "what", "form": "Chhi", "status": "sourced_unverified", "variety_scope": "general_manchati_pattani", "source_id": "lsi-1909-v3p1", "source_locator": "Vol. III, Part I, p. 544, item 93"},
            {"concept": "who", "form": "A-ri", "status": "sourced_unverified", "variety_scope": "general_manchati_pattani", "source_id": "lsi-1909-v3p1", "source_locator": "Vol. III, Part I, p. 544, item 92"},
            {"concept": "where", "form": "a-ti-r", "status": "sourced_unverified", "variety_scope": "general_manchati_pattani", "source_id": "lsi-1909-v3p1", "source_locator": "Vol. III, Part I, p. 455 (prose)"},
            {"concept": "when", "form": "a-pel", "status": "sourced_unverified", "variety_scope": "general_manchati_pattani", "source_id": "lsi-1909-v3p1", "source_locator": "Vol. III, Part I, p. 455 (prose)"},
            {"concept": "why", "form": "Chha-ring", "status": "sourced_unverified", "variety_scope": "general_manchati_pattani", "source_id": "lsi-1909-v3p1", "source_locator": "Vol. III, Part I, p. 544, item 94"},
            {"concept": "how_much_many", "form": "anyo / tai", "status": "sourced_unverified", "variety_scope": "general_manchati_pattani", "source_id": "lsi-1909-v3p1", "source_locator": "Vol. III, Part I, p. 455 (prose); p. 564, item 222"},
        ]

    def level2_numbers(self) -> dict[str, Any]:
        """Level 2: documented cardinals & vigesimal notes (no guessed numerals)."""
        return {
            "system_note": (
                "Both decimal (Grambank GB333=1) and vigesimal elements (Grambank GB335=1; "
                "LSI 1909 p. 455 notes 'nyi-nyi-zau sā' = two twenties ten = fifty) are attested."
            ),
            "documented_cardinals": [
                {"value": 1, "manchati": "Idi", "chamba_lahuli": "Ītti, ī", "source_locator": "LSI 1909, pp. 532-533, item 1"},
                {"value": 2, "manchati": "Juṭ", "chamba_lahuli": "Juṭ", "source_locator": "LSI 1909, pp. 532-533, item 2"},
                {"value": 3, "manchati": "Shumu", "chamba_lahuli": "Shum", "source_locator": "LSI 1909, pp. 532-533, item 3"},
                {"value": 4, "manchati": "Pi", "chamba_lahuli": "Pi", "source_locator": "LSI 1909, pp. 532-533, item 4"},
                {"value": 5, "manchati": "Ngā", "chamba_lahuli": "Ngā", "source_locator": "LSI 1909, pp. 532-533, item 5"},
                {"value": 6, "manchati": "Tᵘrui, trui", "chamba_lahuli": "Trūi", "source_locator": "LSI 1909, pp. 532-533, item 6"},
                {"value": 7, "manchati": "Nyizhi", "chamba_lahuli": "Nhi", "source_locator": "LSI 1909, pp. 532-533, item 7"},
                {"value": 8, "manchati": "Re", "chamba_lahuli": "Rhē", "source_locator": "LSI 1909, pp. 532-533, item 8"},
                {"value": 9, "manchati": "Kū", "chamba_lahuli": "Kū", "source_locator": "LSI 1909, pp. 532-533, item 9"},
                {"value": 10, "manchati": "Sā", "chamba_lahuli": "Sā", "source_locator": "LSI 1909, pp. 532-533, item 10"},
                {"value": 20, "manchati": "Nyiza", "chamba_lahuli": "Nizz", "source_locator": "LSI 1909, pp. 532-533, item 11"},
                {"value": 50, "manchati": "Nyi-nyizo-sā", "chamba_lahuli": None, "source_locator": "LSI 1909, p. 532, item 12"},
                {"value": 100, "manchati": "Rā", "chamba_lahuli": "Rā", "source_locator": "LSI 1909, pp. 532-533, item 13"},
            ],
            "undocumented_ranges": [
                "0 (zero)",
                "11-19 (general Manchāṭī; some Chamba Lāhuḷī teens mentioned on LSI p. 462)",
                "21-49, 51-99, 101-1000, and numbers >1000",
                "Ordinal numbers and numeral classifiers / mathematical expressions",
            ],
            "source_ids": ["lsi-1909-v3p1", "grambank-patt1248"],
        }

    def level3_family_and_people(self) -> dict[str, Any]:
        """Level 3: documented family/kinship vocabulary and LSI sentences."""
        vocab = [
            {"concept": "mother", "form": "Yā", "status": "sourced_unverified", "source_locator": "LSI 1909, p. 536, item 48"},
            {"concept": "father", "form": "Bā", "status": "sourced_unverified", "source_locator": "LSI 1909, p. 536, item 47"},
            {"concept": "elder_brother", "form": "Kākā", "status": "sourced_unverified", "source_locator": "LSI 1909, p. 536, item 49"},
            {"concept": "younger_brother", "form": "Noa", "status": "sourced_unverified", "source_locator": "LSI 1909, p. 536, item 49"},
            {"concept": "sister", "form": "Rhing", "status": "sourced_unverified", "source_locator": "LSI 1909, p. 536, item 50"},
            {"concept": "grandfather", "form": None, "status": "undocumented_needs_community_input", "source_locator": None},
            {"concept": "grandmother", "form": None, "status": "undocumented_needs_community_input", "source_locator": None},
            {"concept": "son", "form": "Yo", "status": "sourced_unverified", "source_locator": "LSI 1909, p. 540, item 55"},
            {"concept": "daughter", "form": "Meo", "status": "sourced_unverified", "source_locator": "LSI 1909, p. 540, item 56"},
            {"concept": "wife", "form": "Me-tsa", "status": "sourced_unverified", "source_locator": "LSI 1909, p. 540, item 53"},
            {"concept": "child", "form": "Kaṭu", "status": "sourced_unverified", "source_locator": "LSI 1909, p. 540, item 54"},
            {"concept": "uncle", "form": "a-gu", "status": "sourced_unverified", "source_locator": "LSI 1909, p. 454 (noted as Tibetan loan)"},
            {"concept": "friend", "form": "yār", "status": "sourced_unverified", "source_locator": "LSI 1909, p. 454 (yār-tang sate, 'together with friends'; Indo-Aryan loan)"},
            {"concept": "man", "form": "Mi", "status": "sourced_unverified", "source_locator": "LSI 1909, p. 536, item 51"},
            {"concept": "woman", "form": "Me-tsi-mi", "status": "sourced_unverified", "source_locator": "LSI 1909, p. 536, item 52"},
        ]
        family_sentences = self._sentences.filter(category="talking_about_family")
        return {"vocabulary": vocab, "sentences": family_sentences}

    def level4_sentences(self, category: str | None = None) -> dict[str, Any]:
        """Level 4: scan-verified everyday sentences and coverage gaps."""
        return {
            "sentences": self._sentences.filter(category=category) if category else self._sentences.all(),
            "covered_topics": [
                "introducing_yourself",
                "asking_questions",
                "talking_about_family",
                "asking_for_directions",
                "buying_something",
                "eating_and_drinking",
                "daily_activities",
            ],
            "pending_community_topics": [
                "going_to_school",
                "talking_about_weather",
                "expressing_emotions",
            ],
        }
