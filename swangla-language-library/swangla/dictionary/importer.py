"""Safe JSON/CSV dictionary importer with licensing checks and backups."""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..unicode_utils import normalize_nfc, normalize_search_key
from .models import DictionaryEntry, EntryValidationError
from .store import DictionaryStore, load_sources_registry


class ImportPolicyError(ValueError):
    """Raised when an import violates source registration or licensing policy."""


@dataclass
class ImportReport:
    """Summary returned after importing candidate entries."""

    added: int = 0
    skipped_duplicates: int = 0
    rejected: list[str] = field(default_factory=list)
    backup_path: Path | None = None
    dry_run: bool = False


def _load_candidate_rows(input_path: Path) -> list[dict[str, Any]]:
    suffix = input_path.suffix.lower()
    if suffix == ".json":
        payload = json.loads(input_path.read_text(encoding="utf-8"))
        if isinstance(payload, dict):
            return list(payload.get("entries", []))
        if isinstance(payload, list):
            return list(payload)
        raise ImportPolicyError(f"Unsupported JSON shape in {input_path}.")
    if suffix == ".csv":
        with input_path.open(encoding="utf-8", newline="") as fh:
            rows = []
            for raw in csv.DictReader(fh):
                row: dict[str, Any] = {
                    k: (v.strip() if isinstance(v, str) and v.strip() != "" else None)
                    for k, v in raw.items()
                }
                if isinstance(row.get("variants"), str):
                    row["variants"] = [
                        v.strip() for v in row["variants"].split(";") if v.strip()
                    ]
                else:
                    row["variants"] = []
                rows.append(row)
            return rows
    raise ImportPolicyError(f"Unsupported import file format: {suffix}")


def import_entries(
    store: DictionaryStore,
    input_path: Path | str,
    *,
    sources_path: Path | str | None = None,
    dry_run: bool = False,
    allow_unregistered_source: bool = False,
) -> ImportReport:
    """Import entries into ``store`` from JSON or CSV.

    Policy enforced:
    - Newly imported source-based entries default to ``sourced_unverified``
      unless explicitly already set to ``unverified`` (``ai_suggested`` and
      auto-promoted ``documented`` / ``community_verified`` are rejected).
    - Every ``source_id`` must exist in ``sources.json`` and have
      ``redistributable: true`` unless ``allow_unregistered_source=True``.
    - A timestamped backup is created before saving non-dry-run imports.
    """
    src_path = Path(input_path)
    candidates = _load_candidate_rows(src_path)
    registry = load_sources_registry(sources_path)

    existing_ids = {e.id for e in store.entries}
    existing_hw = {
        (normalize_search_key(e.headword), e.variety_scope) for e in store.entries
    }
    report = ImportReport(dry_run=dry_run)
    to_add: list[DictionaryEntry] = []

    for idx, raw in enumerate(candidates, start=1):
        try:
            row = dict(raw)
            status = row.get("verification_status") or "sourced_unverified"
            if status in {"documented", "community_verified", "ai_suggested"}:
                raise ImportPolicyError(
                    f"Row {idx} ({row.get('id')}): imported entries must enter as "
                    "'sourced_unverified' (or 'unverified'), not '{status}'."
                )
            row["verification_status"] = status

            if row.get("headword"):
                row["headword"] = normalize_nfc(row["headword"])

            source_id = row.get("source_id")
            if source_id and not allow_unregistered_source:
                meta = registry.get(source_id)
                if meta is None:
                    raise ImportPolicyError(
                        f"Row {idx} ({row.get('id')}): unknown source_id '{source_id}'."
                    )
                if not meta.get("redistributable", False):
                    raise ImportPolicyError(
                        f"Row {idx} ({row.get('id')}): source_id '{source_id}' is marked "
                        "non-redistributable in sources.json and cannot be imported."
                    )

            entry = DictionaryEntry.from_dict(row)
        except (EntryValidationError, ImportPolicyError) as exc:
            report.rejected.append(str(exc))
            continue

        hw_pair = (normalize_search_key(entry.headword), entry.variety_scope)
        if entry.id in existing_ids or hw_pair in existing_hw:
            report.skipped_duplicates += 1
            continue

        existing_ids.add(entry.id)
        existing_hw.add(hw_pair)
        to_add.append(entry)

    report.added = len(to_add)
    if not dry_run and to_add:
        for entry in to_add:
            store.add(entry)
        report.backup_path = store.save(create_backup=True)

    return report
