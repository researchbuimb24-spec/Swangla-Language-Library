"""Indexed SQLite + FTS5 storage backend engineered for 400,000+ entries."""

from __future__ import annotations

import csv
import json
import re
import sqlite3
from pathlib import Path
from typing import Any, Iterable, Iterator

from ..unicode_utils import fold_diacritics, normalize_nfc, normalize_search_key
from .categories import VOCABULARY_TARGET
from .models import EntryValidationError, VALID_VERIFICATION_STATUSES
from .schema_v2 import VocabRecord
from .store import DictionaryStore, default_data_dir, load_sources_registry

_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS entries (
    id TEXT PRIMARY KEY,
    headword TEXT NOT NULL,
    original_transcription TEXT NOT NULL,
    roman_transliteration TEXT,
    devanagari TEXT,
    ipa TEXT,
    english TEXT,
    hindi TEXT,
    pos TEXT,
    semantic_category TEXT,
    gender TEXT,
    singular_form TEXT,
    plural_form TEXT,
    example_sentence TEXT,
    example_translation TEXT,
    dialect_info TEXT,
    village_origin TEXT,
    source_id TEXT,
    source_locator TEXT,
    license TEXT,
    verification_status TEXT NOT NULL,
    variety_scope TEXT NOT NULL,
    dialect_notes TEXT NOT NULL DEFAULT '',
    variants_json TEXT NOT NULL DEFAULT '[]',
    verified_by TEXT,
    search_key TEXT NOT NULL,
    folded_text TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_entries_search_key ON entries(search_key);
CREATE INDEX IF NOT EXISTS idx_entries_category ON entries(semantic_category);
CREATE INDEX IF NOT EXISTS idx_entries_variety ON entries(variety_scope);
CREATE INDEX IF NOT EXISTS idx_entries_status ON entries(verification_status);
CREATE INDEX IF NOT EXISTS idx_entries_source ON entries(source_id);
CREATE INDEX IF NOT EXISTS idx_entries_pos ON entries(pos);
CREATE INDEX IF NOT EXISTS idx_entries_hw_var ON entries(search_key, variety_scope);

CREATE VIRTUAL TABLE IF NOT EXISTS entries_fts USING fts5(
    id UNINDEXED,
    headword,
    original_transcription,
    roman_transliteration,
    devanagari,
    english,
    hindi,
    dialect_notes,
    folded_text,
    tokenize='unicode61'
);

CREATE TABLE IF NOT EXISTS meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""

_COLUMNS = (
    "id",
    "headword",
    "original_transcription",
    "roman_transliteration",
    "devanagari",
    "ipa",
    "english",
    "hindi",
    "pos",
    "semantic_category",
    "gender",
    "singular_form",
    "plural_form",
    "example_sentence",
    "example_translation",
    "dialect_info",
    "village_origin",
    "source_id",
    "source_locator",
    "license",
    "verification_status",
    "variety_scope",
    "dialect_notes",
    "variants_json",
    "verified_by",
    "search_key",
    "folded_text",
)


def default_sqlite_path() -> Path:
    """Return the default SQLite database path under ``data/``."""
    return default_data_dir() / "swangla.db"


def _row_to_record(row: sqlite3.Row) -> VocabRecord:
    return VocabRecord(
        id=row["id"],
        headword=row["headword"],
        original_transcription=row["original_transcription"],
        roman_transliteration=row["roman_transliteration"],
        devanagari=row["devanagari"],
        ipa=row["ipa"],
        english=row["english"],
        hindi=row["hindi"],
        pos=row["pos"],
        semantic_category=row["semantic_category"],
        gender=row["gender"],
        singular_form=row["singular_form"],
        plural_form=row["plural_form"],
        example_sentence=row["example_sentence"],
        example_translation=row["example_translation"],
        dialect_info=row["dialect_info"],
        village_origin=row["village_origin"],
        source_id=row["source_id"],
        source_locator=row["source_locator"],
        license=row["license"],
        verification_status=row["verification_status"],
        variety_scope=row["variety_scope"],
        dialect_notes=row["dialect_notes"] or "",
        variants=json.loads(row["variants_json"] or "[]"),
        verified_by=row["verified_by"],
    )


def _record_tuple(rec: VocabRecord) -> tuple[Any, ...]:
    folded = " ".join(
        fold_diacritics(part)
        for part in (
            rec.headword,
            rec.original_transcription,
            rec.roman_transliteration or "",
            rec.english or "",
            rec.hindi or "",
            " ".join(rec.variants),
        )
        if part
    )
    return (
        rec.id,
        rec.headword,
        rec.original_transcription,
        rec.roman_transliteration,
        rec.devanagari,
        rec.ipa,
        rec.english,
        rec.hindi,
        rec.pos,
        rec.semantic_category,
        rec.gender,
        rec.singular_form,
        rec.plural_form,
        rec.example_sentence,
        rec.example_translation,
        rec.dialect_info,
        rec.village_origin,
        rec.source_id,
        rec.source_locator,
        rec.license,
        rec.verification_status,
        rec.variety_scope,
        rec.dialect_notes,
        json.dumps(rec.variants, ensure_ascii=False),
        rec.verified_by,
        normalize_search_key(rec.headword),
        folded,
    )


class SQLiteDictionaryStore:
    """Scalable SQLite + FTS5 vocabulary store supporting 400K+ entries."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        self.db_path = Path(db_path) if db_path else default_sqlite_path()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL;")
        self.conn.execute("PRAGMA synchronous=NORMAL;")
        self.conn.executescript(_SCHEMA_SQL)
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def __enter__(self) -> "SQLiteDictionaryStore":
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.close()

    def count(self) -> int:
        return int(self.conn.execute("SELECT COUNT(*) FROM entries").fetchone()[0])

    def get(self, entry_id: str) -> VocabRecord | None:
        row = self.conn.execute("SELECT * FROM entries WHERE id = ?", (entry_id,)).fetchone()
        return _row_to_record(row) if row else None

    def bulk_insert(
        self,
        records: Iterable[VocabRecord],
        *,
        batch_size: int = 5000,
        skip_existing: bool = True,
    ) -> dict[str, int]:
        """Stream and insert records in transactional batches (400K-ready)."""
        placeholders = ",".join("?" for _ in _COLUMNS)
        verb = "INSERT OR IGNORE" if skip_existing else "INSERT OR REPLACE"
        insert_sql = f"{verb} INTO entries ({','.join(_COLUMNS)}) VALUES ({placeholders})"
        fts_sql = (
            "INSERT INTO entries_fts "
            "(id, headword, original_transcription, roman_transliteration, "
            "devanagari, english, hindi, dialect_notes, folded_text) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)"
        )

        added = 0
        skipped = 0
        batch: list[VocabRecord] = []

        def _flush(items: list[VocabRecord]) -> None:
            nonlocal added, skipped
            with self.conn:
                for rec in items:
                    rec.validate()
                    tup = _record_tuple(rec)
                    cur = self.conn.execute(insert_sql, tup)
                    if cur.rowcount > 0:
                        if not skip_existing:
                            self.conn.execute("DELETE FROM entries_fts WHERE id = ?", (rec.id,))
                        self.conn.execute(
                            fts_sql,
                            (
                                rec.id,
                                rec.headword,
                                rec.original_transcription,
                                rec.roman_transliteration or "",
                                rec.devanagari or "",
                                rec.english or "",
                                rec.hindi or "",
                                rec.dialect_notes,
                                tup[-1],
                            ),
                        )
                        added += 1
                    else:
                        skipped += 1

        for rec in records:
            batch.append(rec)
            if len(batch) >= batch_size:
                _flush(batch)
                batch.clear()
        if batch:
            _flush(batch)

        return {"added": added, "skipped": skipped}

    def sync_from_json(
        self,
        json_path: Path | str | None = None,
        *,
        sources_path: Path | str | None = None,
        category_map: dict[str, str] | None = None,
    ) -> dict[str, int]:
        """Import existing Phase 1 JSON entries losslessly with original IDs/provenance."""
        store = DictionaryStore(dictionary_path=json_path)
        entries = store.load()
        registry = load_sources_registry(sources_path)
        records = [
            VocabRecord.from_entry(
                e,
                license_name=registry.get(e.source_id or "", {}).get("license"),
                semantic_category=(category_map or {}).get(e.id),
            )
            for e in entries
        ]
        return self.bulk_insert(records, skip_existing=True)

    def bulk_import_file(
        self,
        input_path: Path | str,
        *,
        sources_path: Path | str | None = None,
        batch_size: int = 5000,
        dry_run: bool = False,
    ) -> dict[str, Any]:
        """Stream JSON/CSV candidate records into SQLite with licensing & status guards."""
        path = Path(input_path)
        registry = load_sources_registry(sources_path)
        rejected: list[str] = []

        def _iter_rows() -> Iterator[dict[str, Any]]:
            if path.suffix.lower() == ".csv":
                with path.open(encoding="utf-8", newline="") as fh:
                    for raw in csv.DictReader(fh):
                        cleaned = {
                            k: (v.strip() if isinstance(v, str) and v.strip() != "" else None)
                            for k, v in raw.items()
                        }
                        if isinstance(cleaned.get("variants"), str):
                            cleaned["variants"] = [
                                v.strip() for v in cleaned["variants"].split(";") if v.strip()
                            ]
                        else:
                            cleaned["variants"] = []
                        yield cleaned
            elif path.suffix.lower() == ".json":
                payload = json.loads(path.read_text(encoding="utf-8"))
                rows = payload.get("entries", []) if isinstance(payload, dict) else payload
                yield from rows
            else:
                raise ValueError(f"Unsupported bulk import format: {path.suffix}")

        valid_records: list[VocabRecord] = []
        for idx, raw in enumerate(_iter_rows(), start=1):
            try:
                row = dict(raw)
                status = row.get("verification_status") or "sourced_unverified"
                if status in {"documented", "community_verified", "ai_suggested"}:
                    raise EntryValidationError(
                        f"Row {idx} ({row.get('id')}): cannot bulk-import with status '{status}'."
                    )
                row["verification_status"] = status
                if row.get("headword"):
                    row["headword"] = normalize_nfc(row["headword"])
                sid = row.get("source_id")
                if sid:
                    meta = registry.get(sid)
                    if meta is None or not meta.get("redistributable", False):
                        raise EntryValidationError(
                            f"Row {idx} ({row.get('id')}): source '{sid}' unregistered or non-redistributable."
                        )
                    row.setdefault("license", meta.get("license"))
                rec = VocabRecord.from_dict(row)
                valid_records.append(rec)
            except EntryValidationError as exc:
                rejected.append(str(exc))

        if dry_run:
            return {"added": len(valid_records), "skipped": 0, "rejected": rejected, "dry_run": True}

        res = self.bulk_insert(valid_records, batch_size=batch_size, skip_existing=True)
        return {**res, "rejected": rejected, "dry_run": False}

    def search(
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
        """Fast indexed search using FTS5 prefix matching + structured filters."""
        where: list[str] = []
        params: list[Any] = []

        if query.strip():
            folded = fold_diacritics(query)
            tokens = [tok for tok in re.findall(r"\w+", folded, flags=re.UNICODE) if tok]
            if not tokens:
                return []
            match_expr = " AND ".join(f'"{tok}"*' for tok in tokens)
            where.append("e.id IN (SELECT id FROM entries_fts WHERE entries_fts MATCH ?)")
            params.append(match_expr)

        if semantic_category:
            where.append("e.semantic_category = ?")
            params.append(semantic_category)
        if variety_scope:
            where.append("e.variety_scope = ?")
            params.append(variety_scope)
        if verification_status:
            where.append("e.verification_status = ?")
            params.append(verification_status)
        if source_id:
            where.append("e.source_id = ?")
            params.append(source_id)

        where_sql = f"WHERE {' AND '.join(where)}" if where else ""
        sql = f"SELECT e.* FROM entries e {where_sql} ORDER BY e.id LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        rows = self.conn.execute(sql, params).fetchall()
        return [_row_to_record(r) for r in rows]

    def find_duplicates(self) -> dict[str, list[str]]:
        """Return normalized headwords duplicated within the same variety_scope."""
        rows = self.conn.execute(
            "SELECT search_key, variety_scope, GROUP_CONCAT(id, ',') AS ids, COUNT(*) AS cnt "
            "FROM entries GROUP BY search_key, variety_scope HAVING cnt > 1"
        ).fetchall()
        return {
            f"{r['search_key']} [{r['variety_scope']}]": str(r["ids"]).split(",")
            for r in rows
        }

    def progress_report(self, target: int = VOCABULARY_TARGET) -> dict[str, Any]:
        """Return honest progress report separating all verification statuses."""
        total = self.count()
        status_rows = self.conn.execute(
            "SELECT verification_status, COUNT(*) FROM entries GROUP BY verification_status"
        ).fetchall()
        by_status = {s: 0 for s in VALID_VERIFICATION_STATUSES}
        for status, cnt in status_rows:
            by_status[status] = int(cnt)

        by_variety = {
            r[0]: int(r[1])
            for r in self.conn.execute(
                "SELECT variety_scope, COUNT(*) FROM entries GROUP BY variety_scope ORDER BY variety_scope"
            ).fetchall()
        }
        by_category = {
            (r[0] or "uncategorized"): int(r[1])
            for r in self.conn.execute(
                "SELECT semantic_category, COUNT(*) FROM entries GROUP BY semantic_category ORDER BY semantic_category"
            ).fetchall()
        }
        by_source = {
            (r[0] or "none"): int(r[1])
            for r in self.conn.execute(
                "SELECT source_id, COUNT(*) FROM entries GROUP BY source_id ORDER BY source_id"
            ).fetchall()
        }
        return {
            "target_entries": target,
            "total_entries": total,
            "percent_of_target": round((total / target) * 100, 4) if target else 0.0,
            "remaining_to_target": max(0, target - total),
            "by_verification_status": by_status,
            "by_variety_scope": by_variety,
            "by_semantic_category": by_category,
            "by_source_id": by_source,
            "with_ipa": int(self.conn.execute("SELECT COUNT(*) FROM entries WHERE ipa IS NOT NULL").fetchone()[0]),
            "with_hindi": int(self.conn.execute("SELECT COUNT(*) FROM entries WHERE hindi IS NOT NULL").fetchone()[0]),
            "with_devanagari": int(self.conn.execute("SELECT COUNT(*) FROM entries WHERE devanagari IS NOT NULL").fetchone()[0]),
            "with_example_sentence": int(self.conn.execute("SELECT COUNT(*) FROM entries WHERE example_sentence IS NOT NULL").fetchone()[0]),
            "note": (
                "Progress tracks only verified/sourced records — no fabricated filler entries "
                "are added to simulate the 400,000 target."
            ),
        }
