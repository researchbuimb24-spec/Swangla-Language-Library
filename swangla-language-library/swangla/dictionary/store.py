"""JSON storage backend with atomic writes and automatic backups."""

from __future__ import annotations

import json
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..paths import resolve_data_dir, resolve_sources_path
from .models import DictionaryEntry, EntryValidationError


def default_data_dir() -> Path:
    """Return the resolved ``data/`` directory (checkout, env, or pip install)."""
    return resolve_data_dir()


def default_sources_path() -> Path:
    """Return the resolved ``sources.json`` path (checkout, env, or pip install)."""
    return resolve_sources_path()


def load_sources_registry(path: Path | str | None = None) -> dict[str, dict[str, Any]]:
    """Load ``sources.json`` and return a mapping from ``source_id`` to metadata."""
    sources_path = Path(path) if path is not None else default_sources_path()
    payload = json.loads(sources_path.read_text(encoding="utf-8"))
    sources = payload.get("sources", payload) if isinstance(payload, dict) else payload
    return {item["id"]: item for item in sources}


class DictionaryStore:
    """Manages reading, mutating, backing up, and persisting dictionary JSON files."""

    def __init__(
        self,
        dictionary_path: Path | str | None = None,
        backup_dir: Path | str | None = None,
    ) -> None:
        self.path = Path(dictionary_path) if dictionary_path else default_data_dir() / "dictionary.json"
        self.backup_dir = (
            Path(backup_dir) if backup_dir else self.path.parent / "backups"
        )
        self.metadata: dict[str, Any] = {}
        self.entries: list[DictionaryEntry] = []

    def load(self) -> list[DictionaryEntry]:
        """Load and validate all entries from ``self.path``."""
        if not self.path.exists():
            self.metadata = {}
            self.entries = []
            return self.entries

        raw = json.loads(self.path.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            self.metadata = dict(raw.get("metadata", {}))
            items = raw.get("entries", [])
        elif isinstance(raw, list):
            self.metadata = {}
            items = raw
        else:
            raise EntryValidationError(
                f"Unsupported dictionary structure in {self.path}."
            )

        self.entries = [DictionaryEntry.from_dict(item) for item in items]
        return self.entries

    def create_backup(self) -> Path | None:
        """Create a timestamped backup copy of ``self.path`` if it exists."""
        if not self.path.exists():
            return None
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
        backup_path = self.backup_dir / f"{self.path.stem}.{stamp}.json"
        shutil.copy2(self.path, backup_path)
        return backup_path

    def save(self, create_backup: bool = True) -> Path | None:
        """Atomically persist entries to ``self.path`` (with optional backup)."""
        for entry in self.entries:
            entry.validate()

        backup_path = self.create_backup() if create_backup else None
        self.path.parent.mkdir(parents=True, exist_ok=True)

        payload = {
            "metadata": self.metadata,
            "entries": [entry.to_dict() for entry in self.entries],
        }
        tmp_path = self.path.with_suffix(self.path.suffix + ".tmp")
        tmp_path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        os.replace(tmp_path, self.path)
        return backup_path

    def get(self, entry_id: str) -> DictionaryEntry | None:
        """Return the entry matching ``entry_id``, or None."""
        for entry in self.entries:
            if entry.id == entry_id:
                return entry
        return None

    def add(self, entry: DictionaryEntry) -> None:
        """Validate and append a new entry, rejecting duplicate IDs."""
        entry.validate()
        if self.get(entry.id) is not None:
            raise EntryValidationError(f"Duplicate entry id: '{entry.id}'.")
        self.entries.append(entry)

    def remove(self, entry_id: str) -> bool:
        """Remove the entry with ``entry_id``; returns True if removed."""
        for idx, entry in enumerate(self.entries):
            if entry.id == entry_id:
                del self.entries[idx]
                return True
        return False
