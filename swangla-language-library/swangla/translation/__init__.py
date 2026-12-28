"""Translation research toolkit (no unverified generative MT claimed)."""

from .alignment import Aligner
from .bilingual_dictionary import BilingualDictionary, MT_MODEL_STATUS
from .evaluation import TranslationEvaluator
from .terminology import TerminologyManager
from .translation_memory import TranslationMemory

__all__ = [
    "Aligner",
    "BilingualDictionary",
    "MT_MODEL_STATUS",
    "TerminologyManager",
    "TranslationEvaluator",
    "TranslationMemory",
]
