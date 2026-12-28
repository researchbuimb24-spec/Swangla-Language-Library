"""Controlled workflow: Review -> Approval -> Preview -> Auth Confirm -> Promote / Rollback."""

from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any

from ..auth import require_permission
from ..corpus import CorpusRecord
from ..dictionary import SQLiteDictionaryStore, VocabRecord, format_swg_id
from ..verification import ReviewQueue
from .conflict_detector import detect_vocab_conflicts
from .corpus_sync import promote_modern_sentence, rollback_modern_sentence
from .dictionary_sync import insert_promoted_vocab, rollback_promoted_vocab
from .promotion_history import PromotionHistory


class PromotionError(ValueError):
    """Raised when an ineligible or conflicting record attempts promotion."""


class SubmissionPromoter:
    """Safely promotes approved community records without touching historical data."""

    def __init__(
        self,
        *,
        dictionary_db_path: Path | str | None = None,
        review_db_path: Path | str | None = None,
        promotion_db_path: Path | str | None = None,
        corpus_dir: Path | str | None = None,
    ) -> None:
        self.dictionary_db_path = dictionary_db_path
        self.review_db_path = review_db_path
        self.promotion_db_path = promotion_db_path
        self.corpus_dir = corpus_dir

    def preview(self, item_id: str, *, user: dict[str, Any]) -> dict[str, Any]:
        """Inspect eligibility and conflicts before promoting."""
        require_permission(user, "promotion.preview")
        with ReviewQueue(self.review_db_path) as rq:
            matches = [r for r in rq.list_all() if r["item_id"] == item_id]
        if not matches:
            raise PromotionError(f"Unknown review item '{item_id}'.")
        row = matches[0]
        payload = json.loads(row["payload_json"])
        eligible = (
            row["queue_state"] == "approved"
            and row["current_status"] in {"community_verified", "documented"}
            and bool(payload.get("consent_granted"))
        )
        conflicts: dict[str, Any] = {"has_conflict": False}
        if row["item_type"] == "word":
            with SQLiteDictionaryStore(self.dictionary_db_path) as db:
                conflicts = detect_vocab_conflicts(
                    db,
                    entry_id=f"SWG-PROMO-{item_id}",
                    headword=row["text"],
                    variety_scope=row["variety_scope"],
                )
        return {
            "item_id": item_id,
            "item_type": row["item_type"],
            "queue_state": row["queue_state"],
            "current_status": row["current_status"],
            "eligible": eligible and not conflicts.get("has_conflict", False),
            "conflicts": conflicts,
        }

    def promote(self, item_id: str, *, user: dict[str, Any]) -> dict[str, Any]:
        """Execute authorized promotion of an approved, conflict-free submission."""
        require_permission(user, "promotion.execute")
        prev = self.preview(item_id, user=user)
        if prev["queue_state"] != "approved" or prev["current_status"] not in {
            "community_verified",
            "documented",
        }:
            raise PromotionError(
                f"Item '{item_id}' is not approved for promotion "
                f"(state={prev['queue_state']}, status={prev['current_status']})."
            )
        if prev["conflicts"].get("has_conflict"):
            raise PromotionError(f"Item '{item_id}' has conflicts: {prev['conflicts']}")

        with ReviewQueue(self.review_db_path) as rq:
            row = [r for r in rq.list_all() if r["item_id"] == item_id][0]
        payload = json.loads(row["payload_json"])
        promo_id = f"PRM-{uuid.uuid4().hex[:10].upper()}"

        if row["item_type"] == "word":
            with SQLiteDictionaryStore(self.dictionary_db_path) as db:
                next_seq = db.count() + 1
                target_id = format_swg_id(next_seq)
                while db.get(target_id) is not None:
                    next_seq += 1
                    target_id = format_swg_id(next_seq)
                rec = VocabRecord(
                    id=target_id,
                    headword=row["text"],
                    original_transcription=payload.get("original_spelling") or row["text"],
                    roman_transliteration=payload.get("roman_transliteration"),
                    devanagari=payload.get("devanagari"),
                    ipa=payload.get("speaker_pronunciation"),
                    english=payload.get("english"),
                    hindi=payload.get("hindi"),
                    pos=payload.get("pos"),
                    village_origin=payload.get("village"),
                    source_id="community-fieldwork",
                    source_locator=f"review:{item_id}",
                    license=payload.get("license") or "CC BY 4.0",
                    verification_status=row["current_status"],
                    variety_scope=row["variety_scope"],
                    dialect_notes=payload.get("speaker_reported_note") or "",
                    verified_by=row.get("reviewer_id"),
                )
                insert_promoted_vocab(db, rec)
                snapshot = rec.to_dict()
        else:
            target_id = f"MOD-{item_id}"
            crec = CorpusRecord(
                id=target_id,
                original_text=row["text"],
                transliteration=payload.get("roman_transliteration"),
                translation=payload.get("english_translation"),
                source_id="community-fieldwork",
                source_locator=f"review:{item_id}",
                dialect=row["variety_scope"],
                collection_date=payload.get("collection_date"),
                contributor_attribution=payload.get("contributor_display_name"),
                license=payload.get("license") or "CC BY 4.0",
                verification_status=row["current_status"],
            )
            promote_modern_sentence(crec, corpus_dir=self.corpus_dir)
            snapshot = crec.to_dict()

        with PromotionHistory(self.promotion_db_path) as ph:
            ph.record(
                promotion_id=promo_id,
                item_id=item_id,
                target_id=target_id,
                target_type=row["item_type"],
                promoted_by=str(user["user_id"]),
                snapshot=snapshot,
            )
        return {"promotion_id": promo_id, "item_id": item_id, "target_id": target_id, "status": "promoted"}

    def rollback(self, promotion_id: str, *, user: dict[str, Any], reason: str) -> dict[str, Any]:
        """Roll back a previously promoted record without touching historical data."""
        require_permission(user, "promotion.rollback")
        if not reason or not reason.strip():
            raise PromotionError("Rollback reason is required.")
        with PromotionHistory(self.promotion_db_path) as ph:
            rec = ph.get(promotion_id)
            if rec is None:
                raise PromotionError(f"Unknown promotion_id '{promotion_id}'.")
            if rec["status"] == "rolled_back":
                raise PromotionError(f"Promotion '{promotion_id}' is already rolled back.")
            if rec["target_type"] == "word":
                with SQLiteDictionaryStore(self.dictionary_db_path) as db:
                    rollback_promoted_vocab(db, rec["target_id"])
            else:
                rollback_modern_sentence(rec["target_id"], corpus_dir=self.corpus_dir)
            ph.mark_rolled_back(promotion_id, actor_id=str(user["user_id"]), reason=reason.strip())
        return {"promotion_id": promotion_id, "target_id": rec["target_id"], "status": "rolled_back"}
