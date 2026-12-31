"""Comprehensive data quality & export-readiness reporter (historical vs community)."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any

from ..dictionary import DictionaryStore, find_duplicates
from ..fieldwork import FieldworkSessionManager
from ..fieldwork.fieldwork_session import default_fieldwork_db_path
from ..speech import AudioLinkManager
from ..verification import ReviewQueue
from ..verification.review_queue import default_review_db_path


def generate_quality_report(
    *,
    dictionary_path: str | None = None,
    fieldwork_db_path: str | None = None,
    review_db_path: str | None = None,
    audio_links: AudioLinkManager | None = None,
) -> dict[str, Any]:
    """Generate unified report keeping historical and community datasets separate."""
    hist = DictionaryStore(dictionary_path).load()
    dups = find_duplicates(hist)
    fw_path = Path(fieldwork_db_path) if fieldwork_db_path else default_fieldwork_db_path()
    if fw_path.exists():
        with FieldworkSessionManager(fw_path) as fw:
            new_vocab = fw.list_vocab()
            new_sents = fw.list_sentences()
    else:
        new_vocab = []
        new_sents = []

    rq_path = Path(review_db_path) if review_db_path else default_review_db_path()
    if rq_path.exists():
        with ReviewQueue(rq_path) as rq:
            pending = rq.list_all(queue_state="pending")
            rejected = rq.list_all(queue_state="rejected")
    else:
        pending = []
        rejected = []

    all_dialects = Counter(e.variety_scope for e in hist)
    all_dialects.update(v.variety_scope for v in new_vocab)
    villages = Counter(v.village or "unspecified" for v in new_vocab)

    total_hist = len(hist)
    missing_hindi = sum(1 for e in hist if not e.hindi) + sum(1 for v in new_vocab if not v.hindi)
    missing_ipa = sum(1 for e in hist if not e.ipa) + sum(1 for v in new_vocab if not v.speaker_pronunciation)
    missing_pos = sum(1 for e in hist if not e.pos) + sum(1 for v in new_vocab if not v.pos)
    community_verified = sum(1 for e in hist if e.verification_status == "community_verified") + sum(
        1 for v in new_vocab if v.verification_status == "community_verified"
    )
    documented = sum(1 for e in hist if e.verification_status == "documented") + sum(
        1 for v in new_vocab if v.verification_status == "documented"
    )

    consent_complete = sum(1 for v in new_vocab if v.consent_granted) + sum(
        1 for s in new_sents if s.consent_granted
    )
    total_new = len(new_vocab) + len(new_sents)
    source_complete = sum(1 for e in hist if e.source_id and e.source_locator) + sum(
        1 for v in new_vocab if v.source_note
    )
    audio_linked = audio_links.count() if audio_links else 0

    return {
        "historical_material": {
            "total_historical_entries": total_hist,
            "by_variety": dict(sorted(Counter(e.variety_scope for e in hist).items())),
            "source_complete_entries": sum(1 for e in hist if e.source_id and e.source_locator),
            "blocking_duplicate_ids": len(dups.duplicate_ids),
            "same_variety_duplicates": len(dups.duplicate_headwords_same_variety),
            "cross_variety_cognate_groups": len(dups.cross_variety_headwords),
        },
        "community_fieldwork_material": {
            "total_new_vocab_submissions": len(new_vocab),
            "total_new_sentence_submissions": len(new_sents),
            "total_new_submissions": total_new,
            "village_distribution": dict(sorted(villages.items())),
            "consent_complete_count": consent_complete,
            "consent_completeness_pct": round((consent_complete / total_new) * 100, 2) if total_new else None,
        },
        "verification_summary": {
            "community_verified_entries": community_verified,
            "documented_entries": documented,
            "pending_reviews": len(pending),
            "rejected_entries": len(rejected),
        },
        "dialect_distribution_combined": dict(sorted(all_dialects.items())),
        "field_gaps": {
            "missing_hindi_meanings": missing_hindi,
            "missing_ipa_or_pronunciation": missing_ipa,
            "missing_pos": missing_pos,
        },
        "source_complete_vocab_total": source_complete,
        "audio_recording_links_count": audio_linked,
        "export_readiness": {
            "historical_export_ready": not dups.has_blocking_duplicates and total_hist > 0,
            "community_verified_export_ready": community_verified > 0,
            "community_verified_export_count": community_verified,
        },
    }
