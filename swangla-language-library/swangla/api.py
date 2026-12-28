"""High-level developer-friendly Dictionary facade."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .dictionary import (
    AuditResult,
    DictionaryEntry,
    DictionaryStore,
    DuplicateReport,
    SEMANTIC_CATEGORIES,
    SQLiteDictionaryStore,
    VOCABULARY_TARGET,
    VocabRecord,
    audit_dictionary,
    compute_stats,
    default_sqlite_path,
    find_duplicates,
    search_entries,
)


class Dictionary:
    """Ergonomic entry point for querying and managing Swangla/Pattani vocabulary.

    Supports both the canonical Phase 1 JSON store (``data/dictionary.json``)
    and the indexed SQLite + FTS5 backend (``data/swangla.db``) for 400K+ scale.
    """

    def __init__(
        self,
        dictionary_path: Path | str | None = None,
        db_path: Path | str | None = None,
        sources_path: Path | str | None = None,
    ) -> None:
        self.store = DictionaryStore(dictionary_path=dictionary_path)
        self.store.load()
        self.db_path = Path(db_path) if db_path else default_sqlite_path()
        self.sources_path = sources_path

    def __len__(self) -> int:
        return len(self.store.entries)

    def get(self, entry_id: str) -> DictionaryEntry | None:
        return self.store.get(entry_id)

    def search(
        self,
        query: str = "",
        *,
        field: str = "all",
        variety_scope: str | None = None,
        verification_status: str | None = None,
        source_id: str | None = None,
        diacritic_insensitive: bool = True,
    ) -> list[DictionaryEntry]:
        return search_entries(
            self.store.entries,
            query,
            field=field,
            source_id=source_id,
            verification_status=verification_status,
            variety_scope=variety_scope,
            diacritic_insensitive=diacritic_insensitive,
        )

    def stats(self) -> dict[str, Any]:
        return compute_stats(self.store.entries)

    def audit(self) -> AuditResult:
        return audit_dictionary(self.store.entries, sources_path=self.sources_path)

    def duplicates(self) -> DuplicateReport:
        return find_duplicates(self.store.entries)

    def categories(self) -> list[dict[str, str]]:
        return list(SEMANTIC_CATEGORIES)

    def sync_sqlite(
        self,
        *,
        category_map: dict[str, str] | None = None,
    ) -> dict[str, int]:
        with SQLiteDictionaryStore(self.db_path) as db:
            return db.sync_from_json(
                self.store.path,
                sources_path=self.sources_path,
                category_map=category_map,
            )

    def search_sqlite(
        self,
        query: str = "",
        *,
        semantic_category: str | None = None,
        variety_scope: str | None = None,
        verification_status: str | None = None,
        source_id: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[VocabRecord]:
        with SQLiteDictionaryStore(self.db_path) as db:
            return db.search(
                query,
                semantic_category=semantic_category,
                variety_scope=variety_scope,
                verification_status=verification_status,
                source_id=source_id,
                limit=limit,
                offset=offset,
            )

    def progress_report(self, target: int = VOCABULARY_TARGET) -> dict[str, Any]:
        with SQLiteDictionaryStore(self.db_path) as db:
            if db.count() == 0 and self.store.entries:
                db.sync_from_json(self.store.path, sources_path=self.sources_path)
            return db.progress_report(target=target)
