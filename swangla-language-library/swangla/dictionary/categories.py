"""Structured semantic category taxonomy for the 400,000-entry vocabulary target."""

from __future__ import annotations

VOCABULARY_TARGET = 400_000

SEMANTIC_CATEGORIES: tuple[dict[str, str], ...] = (
    {"slug": "basic_everyday", "label": "Basic everyday vocabulary"},
    {"slug": "family_relationships", "label": "Family and relationships"},
    {"slug": "human_body", "label": "Human body"},
    {"slug": "numbers_counting", "label": "Numbers and counting"},
    {"slug": "colors", "label": "Colors"},
    {"slug": "animals_birds", "label": "Animals and birds"},
    {"slug": "plants_trees", "label": "Plants and trees"},
    {"slug": "food_cooking", "label": "Food and cooking"},
    {"slug": "agriculture", "label": "Agriculture"},
    {"slug": "nature_environment", "label": "Nature and environment"},
    {"slug": "weather_seasons", "label": "Weather and seasons"},
    {"slug": "mountains_geography", "label": "Mountains and geography"},
    {"slug": "education", "label": "Education"},
    {"slug": "school_university", "label": "School and university"},
    {"slug": "science_technology", "label": "Science and technology"},
    {"slug": "mathematics", "label": "Mathematics"},
    {"slug": "medicine_health", "label": "Medicine and health terminology"},
    {"slug": "time_calendar", "label": "Time and calendar"},
    {"slug": "directions_transportation", "label": "Directions and transportation"},
    {"slug": "house_household", "label": "House and household objects"},
    {"slug": "clothing", "label": "Clothing"},
    {"slug": "emotions_feelings", "label": "Emotions and feelings"},
    {"slug": "actions_verbs", "label": "Actions and verbs"},
    {"slug": "adjectives_descriptions", "label": "Adjectives and descriptions"},
    {"slug": "adverbs", "label": "Adverbs"},
    {"slug": "pronouns", "label": "Pronouns"},
    {"slug": "prepositions_postpositions", "label": "Prepositions and postpositions"},
    {"slug": "social_relationships", "label": "Social relationships"},
    {"slug": "cultural_vocabulary", "label": "Cultural vocabulary"},
    {"slug": "traditional_occupations", "label": "Traditional occupations"},
    {"slug": "festivals_traditions", "label": "Festivals and traditions"},
    {"slug": "religious_historical", "label": "Religious and historical terminology"},
    {"slug": "songs_literature", "label": "Traditional songs and literature"},
    {"slug": "modern_terminology", "label": "Modern terminology"},
)

VALID_CATEGORY_SLUGS: frozenset[str] = frozenset(c["slug"] for c in SEMANTIC_CATEGORIES)
CATEGORY_LABELS: dict[str, str] = {c["slug"]: c["label"] for c in SEMANTIC_CATEGORIES}
