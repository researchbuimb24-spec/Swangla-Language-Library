"""Command-line interface for the Swangla Language Python Library."""

from __future__ import annotations

import argparse
import getpass
import json
import os
from pathlib import Path
import sys
from typing import Sequence

from .alphabet import Alphabet
from .archive import CulturalArchive
from .auth import UserRegistry, bootstrap_admin, reset_password
from .corpus import CorpusManager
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
from .fieldwork import (
    FieldworkSessionManager,
    SentenceCollector,
    VocabularyCollector,
    export_verified_vocabulary,
)
from .fieldwork.fieldwork_session import default_fieldwork_db_path
from .grammar import Grammar
from .learning import Learner
from .nlp import SearchEngine
from .phonology import get_consonants, get_vowels
from .research import (
    DialectComparator,
    PhonologicalPatternAnalyzer,
    ResearchSuite,
    VillageDialectResearch,
    generate_quality_report,
)
from .sentences import Phrases, Questions, Sentences
from .translation import TerminologyManager
from .verification import ReviewQueue, Reviewer, ReviewerRegistry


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
    parser.add_argument(
        "--fieldwork-db",
        default=None,
        help="Optional path to fieldwork SQLite DB (defaults to data/fieldwork.db).",
    )
    parser.add_argument(
        "--review-db",
        default=None,
        help="Optional path to verification queue SQLite DB (defaults to data/verification_queue.db).",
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

    # v0.4.0 Researcher tools
    p_cmp = sub.add_parser("compare-dialects", help="Compare two varieties without merging them.")
    p_cmp.add_argument("--variety-a", default="general_manchati_pattani")
    p_cmp.add_argument("--variety-b", default="chamba_lahuli")

    p_phon_rep = sub.add_parser("phonology-report", help="Generate phonological + LSI orthography report.")
    p_phon_rep.add_argument("--variety", default=None)

    sub.add_parser("validate-sources", help="Validate all dictionary references against sources.json.")
    sub.add_parser("corpus-report", help="Generate corpus statistics and sentence structure report.")
    sub.add_parser("archive-stats", help="Show cultural archive counts across 8 categories.")

    p_miss = sub.add_parser("missing-translations", help="Detect missing English/Hindi/IPA/POS fields.")
    p_miss.add_argument("--variety", default=None)

    p_rsearch = sub.add_parser("research-search", help="Search across vocabulary, sentences, questions, and phrases.")
    p_rsearch.add_argument("query")
    p_rsearch.add_argument("--variety", default=None)

    p_exp = sub.add_parser("export-dataset", help="Export dictionary dataset to JSON or CSV.")
    p_exp.add_argument("output_path")
    p_exp.add_argument("--format", choices=["json", "csv"], default="json")

    # v0.5.0 Fieldwork, verification, and quality dashboard
    p_addw = sub.add_parser("fieldwork-add-word", help="Add a consented vocabulary field submission.")
    p_addw.add_argument("original_spelling")
    p_addw.add_argument("--variety", required=True)
    p_addw.add_argument("--english", default=None)
    p_addw.add_argument("--hindi", default=None)
    p_addw.add_argument("--village", default=None)
    p_addw.add_argument("--pos", default=None)
    p_addw.add_argument("--source-note", default=None)
    p_addw.add_argument("--consent", action="store_true", help="Confirm speaker consent was granted.")

    p_adds = sub.add_parser("fieldwork-add-sentence", help="Add a consented sentence field submission.")
    p_adds.add_argument("native_text")
    p_adds.add_argument("--variety", required=True)
    p_adds.add_argument("--english", default=None)
    p_adds.add_argument("--hindi", default=None)
    p_adds.add_argument("--village", default=None)
    p_adds.add_argument("--source-note", default=None)
    p_adds.add_argument("--consent", action="store_true", help="Confirm speaker consent was granted.")

    sub.add_parser("fieldwork-pending", help="List pending verification review items.")

    p_rev = sub.add_parser("fieldwork-review", help="Approve, reject, or request correction on a queued item.")
    p_rev.add_argument("item_id")
    p_rev.add_argument("--action", choices=["approve", "reject", "correct"], required=True)
    p_rev.add_argument("--reviewer", required=True)
    p_rev.add_argument("--role", default="community_elder")
    p_rev.add_argument("--target-status", default="community_verified")
    p_rev.add_argument("--comment", default="")

    sub.add_parser("village-stats", help="Display village-level collection statistics.")
    sub.add_parser("dialect-stats", help="Display dialect-separated historical & fieldwork counts.")

    p_exv = sub.add_parser("export-verified", help="Export community_verified fieldwork vocabulary.")
    p_exv.add_argument("output_path")
    p_exv.add_argument("--format", choices=["json", "csv"], default="json")

    sub.add_parser("quality-report", help="Generate full historical vs fieldwork data quality report.")

    p_srv = sub.add_parser("serve", help="Run the local Research Portal web UI & REST API.")
    p_srv.add_argument("--host", default="127.0.0.1")
    p_srv.add_argument("--port", type=int, default=8000)

    # v0.7.0 Onboarding commands
    p_init = sub.add_parser("init-admin", help="Bootstrap initial administrator account.")
    p_init.add_argument("--username", required=True)
    p_init.add_argument("--user-id", default="admin-001")
    p_init.add_argument("--auth-db", default=None)

    p_cu = sub.add_parser("create-user", help="Create a persistent researcher/reviewer/contributor account.")
    p_cu.add_argument("--user-id", required=True)
    p_cu.add_argument("--username", required=True)
    p_cu.add_argument("--role", required=True)
    p_cu.add_argument("--display-name", default=None)
    p_cu.add_argument("--auth-db", default=None)

    p_rp = sub.add_parser("reset-password", help="Reset a user password and revoke all active sessions.")
    p_rp.add_argument("--user-id", required=True)
    p_rp.add_argument("--actor", required=True)
    p_rp.add_argument("--auth-db", default=None)

    p_du = sub.add_parser("deactivate-user", help="Deactivate an account and revoke active sessions.")
    p_du.add_argument("--user-id", required=True)
    p_du.add_argument("--actor", required=True)
    p_du.add_argument("--auth-db", default=None)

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

    if args.command == "compare-dialects":
        comp = DialectComparator(args.dictionary).compare(args.variety_a, args.variety_b)
        print(json.dumps(comp, ensure_ascii=False, indent=2))
        return 0

    if args.command == "phonology-report":
        rep = PhonologicalPatternAnalyzer(args.dictionary).report(variety_scope=args.variety)
        print(json.dumps(rep, ensure_ascii=False, indent=2))
        return 0

    if args.command == "validate-sources":
        res = ResearchSuite(
            dictionary_path=args.dictionary, db_path=args.db, sources_path=args.sources
        ).validate_sources()
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["ok"] else 1

    if args.command == "corpus-report":
        payload = {
            "corpus_stats": CorpusManager().stats(),
            "sentence_structure": ResearchSuite(dictionary_path=args.dictionary).sentence_structure_report(),
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    if args.command == "archive-stats":
        print(json.dumps(CulturalArchive().stats(), ensure_ascii=False, indent=2))
        return 0

    if args.command == "missing-translations":
        res = TerminologyManager(args.dictionary).missing_translations(variety_scope=args.variety)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    if args.command == "research-search":
        res = SearchEngine(dictionary_path=args.dictionary, db_path=args.db).search_all(
            args.query, variety_scope=args.variety
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    if args.command == "export-dataset":
        out = ResearchSuite(dictionary_path=args.dictionary).export_dictionary(
            args.output_path, fmt=args.format
        )
        print(json.dumps({"exported": str(out), "format": args.format}, ensure_ascii=False, indent=2))
        return 0

    if args.command == "fieldwork-add-word":
        with FieldworkSessionManager(args.fieldwork_db) as fw:
            sub = VocabularyCollector().create(
                submission_id=fw.next_vocab_id(),
                original_spelling=args.original_spelling,
                variety_scope=args.variety,
                consent_granted=args.consent,
                english=args.english,
                hindi=args.hindi,
                village=args.village,
                pos=args.pos,
                source_note=args.source_note,
            )
            sid = fw.add_vocab(sub)
        with ReviewQueue(args.review_db) as rq:
            queued = rq.enqueue(item_id=sid, item_type="word", payload=sub.public_dict())
        print(json.dumps(queued, ensure_ascii=False, indent=2))
        return 0

    if args.command == "fieldwork-add-sentence":
        with FieldworkSessionManager(args.fieldwork_db) as fw:
            sub = SentenceCollector().create(
                submission_id=fw.next_sentence_id(),
                native_text=args.native_text,
                variety_scope=args.variety,
                consent_granted=args.consent,
                english_translation=args.english,
                hindi_translation=args.hindi,
                village=args.village,
                source_note=args.source_note,
            )
            sid = fw.add_sentence(sub)
        with ReviewQueue(args.review_db) as rq:
            queued = rq.enqueue(item_id=sid, item_type="sentence", payload=sub.public_dict())
        print(json.dumps(queued, ensure_ascii=False, indent=2))
        return 0

    if args.command == "fieldwork-pending":
        with ReviewQueue(args.review_db) as rq:
            print(json.dumps(rq.list_pending(), ensure_ascii=False, indent=2))
        return 0

    if args.command == "fieldwork-review":
        registry = ReviewerRegistry()
        registry.register(
            Reviewer(
                reviewer_id=args.reviewer,
                role=args.role,
                can_community_verify=(args.role == "community_elder"),
                can_mark_documented=(args.role in {"community_elder", "linguist"}),
            )
        )
        with ReviewQueue(args.review_db, reviewers=registry) as rq:
            if args.action == "approve":
                res = rq.approve(
                    args.item_id,
                    reviewer_id=args.reviewer,
                    target_status=args.target_status,
                    comment=args.comment or None,
                )
            elif args.action == "reject":
                res = rq.reject(args.item_id, reviewer_id=args.reviewer, comment=args.comment)
            else:
                res = rq.request_correction(args.item_id, reviewer_id=args.reviewer, comment=args.comment)
            matched = [r for r in rq.list_all() if r["item_id"] == args.item_id]
        if args.action == "approve" and matched:
            fw_path = Path(args.fieldwork_db) if args.fieldwork_db else default_fieldwork_db_path()
            if fw_path.exists():
                with FieldworkSessionManager(fw_path) as fw:
                    fw.try_update_status(args.item_id, str(matched[0]["item_type"]), args.target_status)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    if args.command == "village-stats":
        rep = VillageDialectResearch(
            dictionary_path=args.dictionary, fieldwork_db_path=args.fieldwork_db
        ).village_stats()
        print(json.dumps(rep, ensure_ascii=False, indent=2))
        return 0

    if args.command == "dialect-stats":
        rep = VillageDialectResearch(
            dictionary_path=args.dictionary, fieldwork_db_path=args.fieldwork_db
        ).dialect_stats()
        print(json.dumps(rep, ensure_ascii=False, indent=2))
        return 0

    if args.command == "export-verified":
        with FieldworkSessionManager(args.fieldwork_db) as fw:
            res = export_verified_vocabulary(fw, args.output_path, fmt=args.format)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    if args.command == "quality-report":
        rep = generate_quality_report(
            dictionary_path=args.dictionary,
            fieldwork_db_path=args.fieldwork_db,
            review_db_path=args.review_db,
        )
        print(json.dumps(rep, ensure_ascii=False, indent=2))
        return 0

    if args.command == "serve":  # pragma: no cover
        from .api import PortalApp, run_server

        app = PortalApp(
            dictionary_path=args.dictionary,
            fieldwork_db_path=args.fieldwork_db,
            review_db_path=args.review_db,
        )
        run_server(host=args.host, port=args.port, app=app)
        return 0

    if args.command == "init-admin":
        pw = os.environ.get("SWANGLA_ADMIN_PASSWORD") or getpass.getpass("Admin password: ")
        with UserRegistry(args.auth_db) as reg:
            user = bootstrap_admin(reg, username=args.username, user_id=args.user_id, password=pw)
        print(json.dumps(user, ensure_ascii=False, indent=2))
        return 0

    if args.command == "create-user":
        pw = os.environ.get("SWANGLA_NEW_USER_PASSWORD") or getpass.getpass("New user password: ")
        with UserRegistry(args.auth_db) as reg:
            user = reg.create_user(
                user_id=args.user_id,
                username=args.username,
                password=pw,
                role=args.role,
                display_name=args.display_name,
            )
        print(json.dumps(user, ensure_ascii=False, indent=2))
        return 0

    if args.command == "reset-password":
        pw = os.environ.get("SWANGLA_NEW_USER_PASSWORD") or getpass.getpass("New password: ")
        with UserRegistry(args.auth_db) as reg:
            user = reset_password(reg, user_id=args.user_id, new_password=pw, actor_id=args.actor)
        print(json.dumps(user, ensure_ascii=False, indent=2))
        return 0

    if args.command == "deactivate-user":
        with UserRegistry(args.auth_db) as reg:
            user = reg.set_active(args.user_id, False, actor_id=args.actor)
        print(json.dumps(user, ensure_ascii=False, indent=2))
        return 0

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
