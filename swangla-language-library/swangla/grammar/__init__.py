"""Grammar and typology accessors for Pattani / Manchad (`patt1248`)."""

from .overview import (
    get_grambank_features,
    get_wals_features,
    get_word_order_summary,
    load_typology_data,
)
from .topics import GRAMMAR_TOPICS, Grammar

__all__ = [
    "GRAMMAR_TOPICS",
    "Grammar",
    "get_grambank_features",
    "get_wals_features",
    "get_word_order_summary",
    "load_typology_data",
]
