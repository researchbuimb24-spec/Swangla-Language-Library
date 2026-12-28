"""Tests for source attribution and copyright/licensing registry."""

from __future__ import annotations

import json

from swangla.dictionary import DictionaryStore, default_data_dir, load_sources_registry


def test_all_entries_reference_redistributable_registered_sources() -> None:
    registry = load_sources_registry()
    entries = DictionaryStore().load()
    assert entries
    for entry in entries:
        assert entry.source_id in registry, f"Unknown source {entry.source_id}"
        assert registry[entry.source_id]["redistributable"] is True
        assert entry.source_locator


def test_copyrighted_and_unverified_sources_marked_not_imported() -> None:
    registry = load_sources_registry()
    for sid in ("sharma-dd-1982", "sharma-dd-1989", "sharma-sr-2006", "sppel-ciil", "sanchika-ciil"):
        assert sid in registry
        assert registry[sid]["redistributable"] is False
        assert registry[sid]["imported"] is False


def test_ai_suggestions_file_isolated_and_empty() -> None:
    payload = json.loads((default_data_dir() / "ai_suggestions.json").read_text(encoding="utf-8"))
    assert payload["entries"] == []
