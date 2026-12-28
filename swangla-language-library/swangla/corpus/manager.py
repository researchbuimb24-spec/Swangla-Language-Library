"""Corpus manager supporting import/export, dialect separation, and stats."""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path
from typing import Any

from ..dictionary.store import default_data_dir
from ..unicode_utils import normalize_search_key
from .models import CORPUS_DATASETS, CorpusRecord, CorpusValidationError

_CSV_FIELDS = (
    "id",
    "original_text",
    "transliteration",
    "translation",
    "source_id",
    "source_locator",
    "dialect",
    "collection_date",
    "contributor_attribution",
    "license",
    "verification_status",
    "category",
    "notes",
)


def default_corpus_dir() -> Path:
    return default_data_dir() / "corpus"


class CorpusManager:
    """Loads, validates, queries, imports, exports, and summarizes all 9 corpora."""

    def __init__(self, corpus_dir: Path | str | None = None) -> None:
        self.corpus_dir = Path(corpus_dir) if corpus_dir else default_corpus_dir()

    def _path(self, dataset: str) -> Path:
        if dataset not in CORPUS_DATASETS:
            raise CorpusValidationError(
                f"Unknown corpus dataset '{dataset}'. Allowed: {CORPUS_DATASETS}."
            )
        return self.corpus_dir / f"{dataset}.json"

    def load(
        self,
        dataset: str,
        *,
        dialect: str | None = None,
        exclude_neighbours: bool = False,
    ) -> list[CorpusRecord]:
        path = self._path(dataset)
        if not path.exists():
            return []
        payload = json.loads(path.read_text(encoding="utf-8"))
        records = [CorpusRecord.from_dict(item) for item in payload.get("entries", [])]
        if dialect:
            records = [r for r in records if r.dialect == dialect]
        if exclude_neighbours:
            records = [
                r
                for r in records
                if r.dialect not in {"chamba_lahuli", "tinani_excluded", "bunan_excluded"}
            ]
        return records

    def save(self, dataset: str, records: list[CorpusRecord], *, note: str = "") -> Path:
        for r in records:
            r.validate()
        path = self._path(dataset)
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "metadata": {
                "dataset": dataset,
                "count": len(records),
                "by_dialect": dict(sorted(Counter(r.dialect for r in records).items())),
                "note": note,
            },
            "entries": [r.to_dict() for r in records],
        }
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return path

    def export_csv(self, dataset: str, output_path: Path | str) -> Path:
        records = self.load(dataset)
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=_CSV_FIELDS)
            writer.writeheader()
            for rec in records:
                writer.writerow(rec.to_dict())
        return out

    def import_csv(self, dataset: str, input_path: Path | str) -> dict[str, int]:
        existing = self.load(dataset)
        seen_ids = {r.id for r in existing}
        seen_text = {(normalize_search_key(r.original_text), r.dialect) for r in existing}
        added = 0
        skipped = 0
        with Path(input_path).open(encoding="utf-8", newline="") as fh:
            for raw in csv.DictReader(fh):
                cleaned = {k: (v.strip() if v and v.strip() else None) for k, v in raw.items()}
                rec = CorpusRecord.from_dict(cleaned)
                key = (normalize_search_key(rec.original_text), rec.dialect)
                if rec.id in seen_ids or key in seen_text:
                    skipped += 1
                    continue
                seen_ids.add(rec.id)
                seen_text.add(key)
                existing.append(rec)
                added += 1
        if added:
            self.save(dataset, existing)
        return {"added": added, "skipped_duplicates": skipped}

    def stats(self) -> dict[str, Any]:
        datasets: dict[str, Any] = {}
        total = 0
        overall_dialects: Counter[str] = Counter()
        overall_statuses: Counter[str] = Counter()
        for name in CORPUS_DATASETS:
            recs = self.load(name)
            total += len(recs)
            d_cnt = Counter(r.dialect for r in recs)
            s_cnt = Counter(r.verification_status for r in recs)
            overall_dialects.update(d_cnt)
            overall_statuses.update(s_cnt)
            datasets[name] = {
                "count": len(recs),
                "by_dialect": dict(sorted(d_cnt.items())),
                "by_verification_status": dict(sorted(s_cnt.items())),
            }
        return {
            "total_records": total,
            "by_dialect": dict(sorted(overall_dialects.items())),
            "by_verification_status": dict(sorted(overall_statuses.items())),
            "datasets": datasets,
        }
