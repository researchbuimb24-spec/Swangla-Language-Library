"""Structured multilingual corpus management for Pattani / Manchad."""

from .manager import CorpusManager, default_corpus_dir
from .models import CORPUS_DATASETS, CorpusRecord, CorpusValidationError, VALID_CORPUS_DIALECTS

__all__ = [
    "CORPUS_DATASETS",
    "CorpusManager",
    "CorpusRecord",
    "CorpusValidationError",
    "VALID_CORPUS_DIALECTS",
    "default_corpus_dir",
]
