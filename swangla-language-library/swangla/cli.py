"""Command-line interface for the Swangla Language Python Library."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Sequence

from .alphabet import Alphabet
from .culture import LANGUAGE_IDENTITY
from .dictionary import (
    DictionaryStore,
    SEMANTIC_CATEGORIES,
    SQLiteDictionaryStore,
    audit_dictionary,
    compute_stats,
    find_duplicates,
    import_entries,
    search_entries,
)
from .grammar import Grammar
from .learning import Learner
from .phonology import get_consonants, get_vowels
from .sentences import Phrases, Questions, Sentences


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="swangla",
        description=(
            "CLI for the Swangla-associated Pattani/Manchad language library "
            "(Glottocode: patt1248, ISO 639-3: lae)."
        ),
    )
    parser.add_argument(
        "--dictionary",
        default=None,
        help="Optional path to dictionary JSON file (defaults to data/dictionary.json).",
    )
    parser.add_argument(
        "--db",
        default=None,
        help="Optional path to SQLite database file (defaults to data/swangla.db).",
    )
    parser.add_argument(
        "--sources",
        default=None,
        help="Optional path to sources JSON file (defaults to sources.json).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("info", help="Show verified linguistic identity metadata.")
    sub.add_parser("stats", help="Print dictionary statistics as JSON.")
    sub.add_parser("audit", help="Run integrity, attribution, and Unicode audit.")
    sub.add_parser("duplicates", help="Detect duplicate IDs and headwords.")
    sub.add_parser("phonology", help="Display PHOIBLE 2.0 phoneme inventory summary.")
    sub.add_parser("categories", help="List the 34 structured semantic categories.")
    sub.add_parser("progress", help="Print honest progress report toward the 400K target.")
    sub.add_parser("sync-db", help="Sync data/dictionary.json losslessly into SQLite + FTS5.")
    sub.add_parser("alphabet", help="Display documented sound inventory and orthography notes.")
    sub.add_parser("sentences", help="List scan-verified sentences.")
    sub.add_parser("questions", help="List scan-verified questions.")
    sub.add_parser("phrases", help="List scan-verified phrases and imperatives.")

    p_grammar = sub.add_parser("grammar", help="Show grammar topic(s) and cross-source discrepancies.")
    p_grammar.add_argument("topic", nargs="?", default=None, help="Optional topic name.")

    p_learn = sub.add_parser("learn", help="Show beginner learning levels 1-4.")
    p_learn.add_argument("--level", type=int, choices=[1, 2, 3, 4], default=1)

    p_search = sub.add_parser("search", help="Search dictionary entries.")
    p_search.add_argument("query", nargs="?", default="", help="Search query text.")
    p_search.add_argument(
        "--field",
        choices=["all", "headword", "english", "hindi", "ipa", "notes"],
        default="all",
    )
    p_search.add_argument("--variety", default=None, help="Filter by variety_scope.")
    p_search.add_argument("--status", default=None, help="Filter by verification_status.")
    p_search.add_argument("--source", default=None, help="Filter by source_id.")
    p_search.add_argument(
        "--exact-diacritics",
        action="store_true",
        help="Disable diacritic folding during search.",
    )

    p_import = sub.add_parser("import", help="Import JSON or CSV entries with policy checks.")
    p_import.add_argument("input_path", help="Path to JSON or CSV candidate file.")
    p_import.add_argument("--dry-run", action="store_true")

    p_bulk = sub.add_parser("bulk-import", help="Stream bulk JSON/CSV entries into SQLite + FTS5.")
    p_bulk.add_argument("input_path", help="Path to JSON or CSV candidate file.")
    p_bulk.add_argument("--batch-size", type=int, default=5000)
    p_bulk.add_argument("--dry-run", action="store_true")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Entry point for the ``swangla`` CLI."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "info":
        print(json.dumps(LANGUAGE_IDENTITY, ensure_ascii=False, indent=2))
        return 0

    if args.command == "categories":
        print(json.dumps(list(SEMANTIC_CATEGORIES), ensure_ascii=False, indent=2))
        return 0

    if args.command == "phonology":
        consonants = get_consonants()
        vowels = get_vowels()
        print(
            json.dumps(
                {
                    "source_id": "phoible-2.0-ra1778",
                    "consonants": consonants,
                    "vowels": vowels,
                    "consonant_count": len(consonants),
                    "vowel_count": len(vowels),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    if args.command == "alphabet":
        alpha = Alphabet()
        print(
            json.dumps(
                {
                    "vowels": len(alpha.vowels()),
                    "consonants": len(alpha.consonants()),
                    "orthography": alpha.orthography(),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    if args.command == "grammar":
        g = Grammar()
        if args.topic:
            data = g.get_topic(args.topic)
            if data is None:
                print(json.dumps({"error": f"Unknown topic '{args.topic}'", "available": g.topics()}))
                return 1
            print(json.dumps({args.topic: data}, ensure_ascii=False, indent=2))
        else:
            print(
                json.dumps(
                    {
                        "topics": g.topics(),
                        "word_order": g.word_order(),
                        "discrepancies": g.discrepancies(),
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
        return 0

    if args.command == "learn":
        learner = Learner()
        payload = {
            1: learner.level1_basic_words,
            2: learner.level2_numbers,
            3: learner.level3_family_and_people,
            4: learner.level4_sentences,
        }[args.level]()
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    if args.command == "sentences":
        print(json.dumps(Sentences().all(), ensure_ascii=False, indent=2))
        return 0

    if args.command == "questions":
        print(json.dumps(Questions().all(), ensure_ascii=False, indent=2))
        return 0

    if args.command == "phrases":
        print(json.dumps(Phrases().all(), ensure_ascii=False, indent=2))
        return 0

    if args.command == "sync-db":
        with SQLiteDictionaryStore(args.db) as db:
            res = db.sync_from_json(args.dictionary, sources_path=args.sources)
            print(json.dumps({**res, "total_in_db": db.count()}, ensure_ascii=False, indent=2))
        return 0

    if args.command == "progress":
        with SQLiteDictionaryStore(args.db) as db:
            if db.count() == 0:
                db.sync_from_json(args.dictionary, sources_path=args.sources)
            print(json.dumps(db.progress_report(), ensure_ascii=False, indent=2))
        return 0

    if args.command == "bulk-import":
        with SQLiteDictionaryStore(args.db) as db:
            res = db.bulk_import_file(
                args.input_path,
                sources_path=args.sources,
                batch_size=args.batch_size,
                dry_run=args.dry_run,
            )
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return 0 if not res["rejected"] else 1

    store = DictionaryStore(dictionary_path=args.dictionary)
    store.load()

    if args.command == "stats":
        print(json.dumps(compute_stats(store.entries), ensure_ascii=False, indent=2))
        return 0

    if args.command == "search":
        hits = search_entries(
            store.entries,
            args.query,
            field=args.field,
            source_id=args.source,
            verification_status=args.status,
            variety_scope=args.variety,
            diacritic_insensitive=not args.exact_diacritics,
        )
        print(json.dumps([h.to_dict() for h in hits], ensure_ascii=False, indent=2))
        return 0

    if args.command == "duplicates":
        report = find_duplicates(store.entries)
        print(
            json.dumps(
                {
                    "duplicate_ids": report.duplicate_ids,
                    "duplicate_headwords_same_variety": {
                        f"{hw} [{var}]": ids
                        for (hw, var), ids in report.duplicate_headwords_same_variety.items()
                    },
                    "cross_variety_headwords": report.cross_variety_headwords,
                    "duplicate_english_same_variety": {
                        f"{en} [{var}]": ids
                        for (en, var), ids in report.duplicate_english_same_variety.items()
                    },
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 1 if report.has_blocking_duplicates else 0

    if args.command == "audit":
        result = audit_dictionary(store.entries, sources_path=args.sources)
        print(
            json.dumps(
                {
                    "ok": result.ok,
                    "error_count": len(result.errors),
                    "warning_count": len(result.warnings),
                    "errors": result.errors,
                    "warnings": result.warnings,
                    "stats": result.stats,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0 if result.ok else 1

    if args.command == "import":
        report = import_entries(
            store,
            args.input_path,
            sources_path=args.sources,
            dry_run=args.dry_run,
        )
        print(
            json.dumps(
                {
                    "added": report.added,
                    "skipped_duplicates": report.skipped_duplicates,
                    "rejected": report.rejected,
                    "backup_path": str(report.backup_path) if report.backup_path else None,
                    "dry_run": report.dry_run,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0 if not report.rejected else 1

    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
