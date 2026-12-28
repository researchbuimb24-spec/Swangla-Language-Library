"""Swangla Language Python Library.

Research-based computational linguistics library for the Swangla-associated
variety of Pattani / Manchad (Glottocode: ``patt1248``, ISO 639-3: ``lae``)
spoken in the Pattan Valley, Lahaul and Spiti, Himachal Pradesh, India.
"""

from .alphabet import Alphabet, Transliterator
from .api import Dictionary
from .dictionary import (
    DictionaryEntry,
    DictionaryStore,
    SEMANTIC_CATEGORIES,
    SQLiteDictionaryStore,
    VALID_VARIETY_SCOPES,
    VALID_VERIFICATION_STATUSES,
    VOCABULARY_TARGET,
    VocabRecord,
    format_swg_id,
)
from .grammar import Grammar
from .learning import Learner
from .sentences import Conversations, Phrases, Proverbs, Questions, Sentences

__version__ = "0.2.0"
__language_name__ = "Pattani / Manchad (Swangla-associated variety)"
__glottocode__ = "patt1248"
__iso639_3__ = "lae"

__all__ = [
    "__version__",
    "__language_name__",
    "__glottocode__",
    "__iso639_3__",
    "Alphabet",
    "Conversations",
    "Dictionary",
    "DictionaryEntry",
    "DictionaryStore",
    "Grammar",
    "Learner",
    "Phrases",
    "Proverbs",
    "Questions",
    "SEMANTIC_CATEGORIES",
    "SQLiteDictionaryStore",
    "Sentences",
    "Transliterator",
    "VALID_VARIETY_SCOPES",
    "VALID_VERIFICATION_STATUSES",
    "VOCABULARY_TARGET",
    "VocabRecord",
    "format_swg_id",
]
