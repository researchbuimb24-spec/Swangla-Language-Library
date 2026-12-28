"""Dictionary storage, search, verification, import, audit, and 400K SQLite backend."""

from .audit import AuditResult, audit_dictionary, compute_stats
from .categories import (
    CATEGORY_LABELS,
    SEMANTIC_CATEGORIES,
    VALID_CATEGORY_SLUGS,
    VOCABULARY_TARGET,
)
from .duplicates import DuplicateReport, find_duplicates
from .importer import ImportPolicyError, ImportReport, import_entries
from .models import (
    DictionaryEntry,
    EntryValidationError,
    SOURCED_STATUSES,
    VALID_VARIETY_SCOPES,
    VALID_VERIFICATION_STATUSES,
)
from .pipeline import acquisition_breakdown, import_from_sqlite
from .schema_v2 import VocabRecord, format_swg_id
from .search import search_entries
from .sqlite_store import SQLiteDictionaryStore, default_sqlite_path
from .store import DictionaryStore, default_data_dir, default_sources_path, load_sources_registry
from .verification import VerificationError, transition_status

__all__ = [
    "AuditResult",
    "CATEGORY_LABELS",
    "DictionaryEntry",
    "DictionaryStore",
    "DuplicateReport",
    "EntryValidationError",
    "ImportPolicyError",
    "ImportReport",
    "SEMANTIC_CATEGORIES",
    "SOURCED_STATUSES",
    "SQLiteDictionaryStore",
    "VALID_CATEGORY_SLUGS",
    "VALID_VARIETY_SCOPES",
    "VALID_VERIFICATION_STATUSES",
    "VOCABULARY_TARGET",
    "VerificationError",
    "VocabRecord",
    "acquisition_breakdown",
    "audit_dictionary",
    "compute_stats",
    "default_data_dir",
    "default_sources_path",
    "default_sqlite_path",
    "find_duplicates",
    "format_swg_id",
    "import_entries",
    "import_from_sqlite",
    "load_sources_registry",
    "search_entries",
    "transition_status",
]
