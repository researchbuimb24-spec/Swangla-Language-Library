"""Controlled submission promotion, sync, conflict detection, and rollback."""

from .conflict_detector import detect_vocab_conflicts
from .corpus_sync import promote_modern_sentence, rollback_modern_sentence
from .dictionary_sync import HistoricalProtectionError, insert_promoted_vocab, rollback_promoted_vocab
from .promotion_history import PromotionHistory, default_integration_db_path
from .submission_promoter import PromotionError, SubmissionPromoter

__all__ = [
    "HistoricalProtectionError",
    "PromotionError",
    "PromotionHistory",
    "SubmissionPromoter",
    "default_integration_db_path",
    "detect_vocab_conflicts",
    "insert_promoted_vocab",
    "promote_modern_sentence",
    "rollback_modern_sentence",
    "rollback_promoted_vocab",
]
