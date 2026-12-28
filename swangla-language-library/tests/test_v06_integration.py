"""Tests for v0.6.0 controlled promotion, conflicts, historical protection, and rollback."""

from __future__ import annotations

from pathlib import Path

import pytest

from swangla.auth import AccessDeniedError
from swangla.corpus import CorpusManager
from swangla.dictionary import SQLiteDictionaryStore
from swangla.integration import (
    HistoricalProtectionError,
    PromotionError,
    SubmissionPromoter,
    rollback_promoted_vocab,
)
from swangla.verification import ReviewQueue, Reviewer, ReviewerRegistry


def test_promotion_preview_conflict_execute_and_rollback(tmp_path: Path) -> None:
    dict_db = tmp_path / "swangla.db"
    rq_db = tmp_path / "rq.db"
    promo_db = tmp_path / "promo.db"
    corpus_dir = tmp_path / "corpus"

    # Copy baseline historical entries into isolated temp SQLite DB
    with SQLiteDictionaryStore(dict_db) as db:
        db.sync_from_json()
        assert db.count() == 147
        with pytest.raises(HistoricalProtectionError):
            rollback_promoted_vocab(db, "lae-lsi-m-0001")

    revs = ReviewerRegistry()
    revs.register(Reviewer(reviewer_id="rev-1", role="reviewer", can_community_verify=True))
    with ReviewQueue(rq_db, reviewers=revs) as rq:
        # Conflict item (matches existing Manchati 'Ti')
        rq.enqueue(
            item_id="CONFLICT-1",
            item_type="word",
            payload={"original_spelling": "Ti", "variety_scope": "general_manchati_pattani", "consent_granted": True},
        )
        rq.approve("CONFLICT-1", reviewer_id="rev-1", target_status="community_verified")

        # Clean new word
        rq.enqueue(
            item_id="NEW-WORD-1",
            item_type="word",
            payload={"original_spelling": "UniqueDemoWord", "variety_scope": "swangla_specific", "consent_granted": True},
        )
        rq.approve("NEW-WORD-1", reviewer_id="rev-1", target_status="community_verified")

        # Clean modern sentence
        rq.enqueue(
            item_id="NEW-SENT-1",
            item_type="sentence",
            payload={"native_text": "Demo modern sentence", "variety_scope": "swangla_specific", "consent_granted": True},
        )
        rq.approve("NEW-SENT-1", reviewer_id="rev-1", target_status="community_verified")

    admin_user = {"user_id": "adm-1", "role": "admin", "is_active": True}
    contrib_user = {"user_id": "c-1", "role": "community_contributor", "is_active": True}
    promoter = SubmissionPromoter(
        dictionary_db_path=dict_db,
        review_db_path=rq_db,
        promotion_db_path=promo_db,
        corpus_dir=corpus_dir,
    )

    with pytest.raises(AccessDeniedError):
        promoter.promote("NEW-WORD-1", user=contrib_user)

    # Conflict blocked from promotion
    c_prev = promoter.preview("CONFLICT-1", user=admin_user)
    assert c_prev["eligible"] is False
    assert c_prev["conflicts"]["protects_historical_entry"] is True
    with pytest.raises(PromotionError):
        promoter.promote("CONFLICT-1", user=admin_user)

    # Promote word + rollback without harming 147 historical rows
    res_w = promoter.promote("NEW-WORD-1", user=admin_user)
    with SQLiteDictionaryStore(dict_db) as db:
        assert db.count() == 148
    promoter.rollback(res_w["promotion_id"], user=admin_user, reason="Test rollback")
    with SQLiteDictionaryStore(dict_db) as db:
        assert db.count() == 147

    # Promote modern sentence + rollback
    res_s = promoter.promote("NEW-SENT-1", user=admin_user)
    assert len(CorpusManager(corpus_dir).load("modern_sentences")) == 1
    promoter.rollback(res_s["promotion_id"], user=admin_user, reason="Test sentence rollback")
    assert len(CorpusManager(corpus_dir).load("modern_sentences")) == 0
