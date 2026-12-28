"""Phase 3 tests for community submission, privacy consent, audio, and review history."""

from __future__ import annotations

from pathlib import Path

import pytest

from swangla.community import CommunitySubmissionStore, WorkflowError


def test_community_workflow_privacy_and_history(tmp_path: Path) -> None:
    audio_file = tmp_path / "sample.wav"
    audio_file.write_bytes(b"RIFF-mock-audio-bytes")

    with CommunitySubmissionStore(tmp_path / "community.db") as store:
        # Consent mandatory.
        with pytest.raises(WorkflowError):
            store.submit(
                submission_type="word",
                headword_or_text="Test",
                dialect="swangla_specific",
                contributor_id="u1",
                consent_granted=False,
            )

        # Submit without public attribution consent.
        sid = store.submit(
            submission_type="audio",
            headword_or_text="Ti",
            translation_english="Water",
            dialect="swangla_specific",
            village_origin="Pattan Valley",
            contributor_id="u1",
            contributor_name="Private Speaker Name",
            public_attribution_allowed=False,
            consent_granted=True,
            audio_path=audio_file,
            audio_duration_sec=1.2,
        )
        view = store.public_view(sid)
        assert view["contributor_attribution"] == "Anonymous contributor"
        assert "Private Speaker Name" not in str(view)
        assert len(view["audio_sha256"]) == 64

        store.approve(sid, reviewer_id="rev-1", note="Verified against speaker audio.")
        assert store.public_view(sid)["status"] == "approved_community_verified"
        hist = store.history(sid)
        assert len(hist) == 2
        assert [h["action"] for h in hist] == ["submitted", "approved"]

        # Reject requires non-empty reason.
        sid2 = store.submit(
            submission_type="sentence",
            headword_or_text="Candidate",
            dialect="unknown",
            contributor_id="u2",
            contributor_name="Public Contributor",
            public_attribution_allowed=True,
            consent_granted=True,
        )
        assert store.public_view(sid2)["contributor_attribution"] == "Public Contributor"
        with pytest.raises(WorkflowError):
            store.reject(sid2, reviewer_id="rev-1", reason="   ")
        store.reject(sid2, reviewer_id="rev-1", reason="Duplicate or unclear dialect origin.")
        assert store.public_view(sid2)["status"] == "rejected"
