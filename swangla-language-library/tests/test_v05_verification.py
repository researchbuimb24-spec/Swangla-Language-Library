"""Tests for v0.5.0 verification queue, RBAC permissions, quality checks, and immutability."""

from __future__ import annotations

from pathlib import Path

import pytest

from swangla.verification import (
    AuthorizationError,
    ImmutableHistoryError,
    ReviewQueue,
    Reviewer,
    ReviewerRegistry,
    VerificationHistory,
    VerificationWorkflowError,
    run_submission_quality_checks,
)


def test_verification_rbac_ai_guard_and_immutable_history(tmp_path: Path) -> None:
    reviewers = ReviewerRegistry()
    reviewers.register(Reviewer(reviewer_id="basic-1", role="contributor_reviewer", can_community_verify=False))
    reviewers.register(Reviewer(reviewer_id="elder-1", role="community_elder", can_community_verify=True, can_mark_documented=True))

    vh = VerificationHistory()
    vh.append(item_id="X-1", action="enqueued", actor_id="u1", status_before=None, status_after="unverified")
    with pytest.raises(ImmutableHistoryError):
        vh.clear()
    with pytest.raises(ImmutableHistoryError):
        vh.delete(1)

    with ReviewQueue(tmp_path / "q.db", reviewers=reviewers) as rq:
        # AI suggestion blocked from promotion to community_verified
        rq.enqueue(
            item_id="AI-1",
            item_type="word",
            payload={
                "original_spelling": "Guess",
                "variety_scope": "swangla_specific",
                "consent_granted": True,
                "verification_status": "ai_suggested",
            },
        )
        with pytest.raises(VerificationWorkflowError):
            rq.approve("AI-1", reviewer_id="elder-1", target_status="community_verified")

        # Duplicate quality check detects existing LSI Manchati 'Ti'
        qc = run_submission_quality_checks(
            {"original_spelling": "Ti", "variety_scope": "general_manchati_pattani", "consent_granted": True, "hindi": None}
        )
        assert qc["ok"] is True
        assert qc["duplicate_candidates"]

        # Valid submission enqueued
        rq.enqueue(
            item_id="FW-1",
            item_type="word",
            payload={
                "original_spelling": "NewWord",
                "variety_scope": "swangla_specific",
                "consent_granted": True,
                "verification_status": "unverified",
            },
        )
        # Unauthorized reviewer cannot community_verify
        with pytest.raises(AuthorizationError):
            rq.approve("FW-1", reviewer_id="basic-1", target_status="community_verified")

        # Authorized elder approves
        rq.approve("FW-1", reviewer_id="elder-1", target_status="community_verified", comment="Confirmed.")
        assert len(rq.history("FW-1")) == 2
        with pytest.raises(ImmutableHistoryError):
            rq.delete_history(1)

        # Correction request & rejection require comments
        rq.enqueue(
            item_id="FW-2",
            item_type="word",
            payload={"original_spelling": "Unclear", "variety_scope": "unknown", "consent_granted": True},
        )
        with pytest.raises(VerificationWorkflowError):
            rq.reject("FW-2", reviewer_id="basic-1", comment="  ")
        rq.request_correction("FW-2", reviewer_id="basic-1", comment="Clarify village.")
        rq.reject("FW-2", reviewer_id="basic-1", comment="Insufficient provenance.")
        assert len(rq.history("FW-2")) == 3
