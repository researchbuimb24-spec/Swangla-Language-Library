"""Sentence, question, phrase, conversation, and proverb corpus accessors."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..dictionary.store import default_data_dir
from ..unicode_utils import fold_diacritics


class _BaseCorpus:
    filename: str = ""

    def __init__(self, data_dir: Path | str | None = None) -> None:
        self.data_dir = Path(data_dir) if data_dir else default_data_dir()

    def _payload(self) -> dict[str, Any]:
        return json.loads((self.data_dir / self.filename).read_text(encoding="utf-8"))

    def metadata(self) -> dict[str, Any]:
        return dict(self._payload().get("metadata", {}))

    def all(self) -> list[dict[str, Any]]:
        return list(self._payload().get("entries", []))

    def count(self) -> int:
        return len(self.all())

    def filter(
        self,
        *,
        category: str | None = None,
        variety_scope: str | None = None,
        verification_status: str | None = None,
    ) -> list[dict[str, Any]]:
        items = self.all()
        if category:
            items = [x for x in items if x.get("category") == category]
        if variety_scope:
            items = [x for x in items if x.get("variety_scope") == variety_scope]
        if verification_status:
            items = [x for x in items if x.get("verification_status") == verification_status]
        return items

    def search(self, query: str) -> list[dict[str, Any]]:
        needle = fold_diacritics(query)
        if not needle:
            return self.all()
        hits: list[dict[str, Any]] = []
        for item in self.all():
            fields = [
                str(item.get("native_text") or ""),
                str(item.get("english_translation") or ""),
                str(item.get("hindi_translation") or ""),
                str(item.get("word_by_word") or ""),
                str(item.get("grammar_explanation") or ""),
            ]
            if any(needle in fold_diacritics(f) for f in fields if f):
                hits.append(item)
        return hits


class Sentences(_BaseCorpus):
    filename = "sentences.json"


class Questions(_BaseCorpus):
    filename = "questions.json"


class Phrases(_BaseCorpus):
    filename = "phrases.json"


class Conversations(_BaseCorpus):
    filename = "conversations.json"


class Proverbs(_BaseCorpus):
    filename = "proverbs.json"
