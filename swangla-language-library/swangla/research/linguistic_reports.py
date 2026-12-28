"""Integrated linguistic research reports: sources, sentences, frequency, history."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from ..dictionary import DictionaryStore, SQLiteDictionaryStore, acquisition_breakdown, load_sources_registry
from ..morphology import SOURCE_DISCREPANCIES
from ..nlp import CorpusAnalyzer, Tokenizer
from ..sentences import Sentences


class ResearchSuite:
    """High-level research reporting and dataset export helpers."""

    def __init__(
        self,
        *,
        dictionary_path: str | None = None,
        db_path: str | None = None,
        sources_path: str | None = None,
    ) -> None:
        self.dictionary_path = dictionary_path
        self.db_path = db_path
        self.sources_path = sources_path

    def validate_sources(self) -> dict[str, Any]:
        """Validate every dictionary entry against sources.json licensing and IDs."""
        registry = load_sources_registry(self.sources_path)
        entries = DictionaryStore(self.dictionary_path).load()
        missing_source: list[str] = []
        non_redistributable: list[str] = []
        used_sources: set[str] = set()

        for e in entries:
            if not e.source_id or e.source_id not in registry:
                missing_source.append(e.id)
                continue
            used_sources.add(e.source_id)
            if not registry[e.source_id].get("redistributable", False):
                non_redistributable.append(e.id)

        imported = [sid for sid, meta in registry.items() if meta.get("imported")]
        registered_only = [sid for sid, meta in registry.items() if not meta.get("imported")]
        return {
            "ok": not missing_source and not non_redistributable,
            "total_registered_sources": len(registry),
            "imported_sources": sorted(imported),
            "registered_only_sources": sorted(registered_only),
            "sources_referenced_by_dictionary": sorted(used_sources),
            "missing_source_entries": missing_source,
            "non_redistributable_entries": non_redistributable,
            "cross_source_discrepancies": list(SOURCE_DISCREPANCIES),
        }

    def historical_vs_modern(self) -> dict[str, Any]:
        with SQLiteDictionaryStore(self.db_path) as db:
            if db.count() == 0:
                db.sync_from_json(self.dictionary_path, sources_path=self.sources_path)
            return acquisition_breakdown(db)

    def sentence_structure_report(self) -> dict[str, Any]:
        tok = Tokenizer()
        sents = Sentences().all()
        lengths = [len(tok.tokenize(s["native_text"])) for s in sents]
        analyzer = CorpusAnalyzer()
        stats = analyzer.analyze_records(sents)
        return {
            "sentence_count": len(sents),
            "min_tokens": min(lengths) if lengths else 0,
            "max_tokens": max(lengths) if lengths else 0,
            "mean_tokens": round(sum(lengths) / len(lengths), 2) if lengths else 0.0,
            "corpus_frequency_stats": stats,
        }

    def export_dictionary(self, output_path: Path | str, *, fmt: str = "json") -> Path:
        entries = DictionaryStore(self.dictionary_path).load()
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        if fmt == "json":
            out.write_text(
                json.dumps([e.to_dict() for e in entries], ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            return out
        if fmt == "csv":
            fields = list(entries[0].to_dict().keys()) if entries else ["id", "headword"]
            with out.open("w", encoding="utf-8", newline="") as fh:
                writer = csv.DictWriter(fh, fieldnames=fields)
                writer.writeheader()
                for e in entries:
                    row = e.to_dict()
                    row["variants"] = ";".join(row.get("variants") or [])
                    writer.writerow(row)
            return out
        raise ValueError(f"Unsupported export format: {fmt}")
