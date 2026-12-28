"""Unified search engine across dictionary JSON, SQLite FTS5, and corpora."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from ..dictionary import DictionaryStore, SQLiteDictionaryStore, search_entries
from ..sentences import Phrases, Questions, Sentences


class SearchEngine:
    """Cross-resource Unicode-aware search for developers and researchers."""

    def __init__(
        self,
        *,
        dictionary_path: Path | str | None = None,
        db_path: Path | str | None = None,
        data_dir: Path | str | None = None,
    ) -> None:
        self.dictionary_path = dictionary_path
        self.db_path = db_path
        self.data_dir = data_dir

    def search_all(
        self,
        query: str,
        *,
        variety_scope: str | None = None,
        use_sqlite: bool = False,
    ) -> dict[str, Any]:
        if use_sqlite:
            with SQLiteDictionaryStore(self.db_path) as db:
                vocab_hits = [r.to_dict() for r in db.search(query, variety_scope=variety_scope)]
        else:
            store = DictionaryStore(self.dictionary_path)
            vocab_hits = [
                e.to_dict()
                for e in search_entries(store.load(), query, variety_scope=variety_scope)
            ]

        sent_hits = Sentences(self.data_dir).search(query)
        q_hits = Questions(self.data_dir).search(query)
        p_hits = Phrases(self.data_dir).search(query)
        if variety_scope:
            sent_hits = [x for x in sent_hits if x.get("variety_scope") == variety_scope]
            q_hits = [x for x in q_hits if x.get("variety_scope") == variety_scope]
            p_hits = [x for x in p_hits if x.get("variety_scope") == variety_scope]

        return {
            "query": query,
            "vocabulary": vocab_hits,
            "sentences": sent_hits,
            "questions": q_hits,
            "phrases": p_hits,
            "total_hits": len(vocab_hits) + len(sent_hits) + len(q_hits) + len(p_hits),
        }
