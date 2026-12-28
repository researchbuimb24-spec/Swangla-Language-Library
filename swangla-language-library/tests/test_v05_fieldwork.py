"""Tests for v0.5.0 fieldwork collectors, consent, anonymity, sessions, and export."""

from __future__ import annotations

from pathlib import Path

import pytest

from swangla.fieldwork import (
    FieldworkError,
    FieldworkSessionManager,
    SentenceCollector,
    SpeakerProfile,
    SpeakerRegistry,
    VillageRecord,
    VillageRegistry,
    VocabularyCollector,
    export_collection_csv,
    export_collection_json,
    export_verified_vocabulary,
)


def test_speaker_and_village_registries_enforce_consent_and_anonymity() -> None:
    sr = SpeakerRegistry()
    with pytest.raises(FieldworkError):
        sr.register(
            SpeakerProfile(speaker_id="sp-0", variety_scope="swangla_specific", consent_granted=False)
        )
    sr.register(
        SpeakerProfile(
            speaker_id="sp-1",
            variety_scope="swangla_specific",
            consent_granted=True,
            public_attribution_allowed=False,
            display_name="Private Elder",
        )
    )
    assert sr.list_public()[0]["display_name"] == "Anonymous speaker"

    vr = VillageRegistry()
    vr.register(VillageRecord(village_id="v-1", name="TestVillage", valley="Pattan", variety_scope="swangla_specific"))
    assert len(vr.by_variety("swangla_specific")) == 1
    assert vr.by_variety("chamba_lahuli") == []


def test_vocab_and_sentence_collectors_keep_missing_fields_none() -> None:
    vc = VocabularyCollector()
    with pytest.raises(FieldworkError):
        vc.create(original_spelling="X", variety_scope="swangla_specific", consent_granted=False)
    with pytest.raises(FieldworkError):
        vc.create(
            original_spelling="X",
            variety_scope="swangla_specific",
            consent_granted=True,
            verification_status="community_verified",
        )

    sub = vc.create(
        original_spelling="Ti",
        variety_scope="swangla_specific",
        consent_granted=True,
        english="Water",
        village="TestVillage",
        contributor_display_name="Private Contributor",
        public_attribution_allowed=False,
    )
    assert sub.hindi is None
    assert sub.devanagari is None
    assert sub.pos is None
    assert sub.speaker_pronunciation is None
    assert sub.public_dict()["contributor_display_name"] == "Anonymous contributor"

    sc = SentenceCollector()
    sent = sc.create(native_text="Sample", variety_scope="general_manchati_pattani", consent_granted=True)
    assert sent.english_translation is None
    assert sent.hindi_translation is None


def test_fieldwork_sessions_and_exports(tmp_path: Path) -> None:
    db = tmp_path / "fw.db"
    vc = VocabularyCollector()
    sc = SentenceCollector()
    with FieldworkSessionManager(db) as fw:
        ses = fw.start_session(researcher_id="r-1", variety_scope="swangla_specific", village="TestV")
        v1 = vc.create(
            original_spelling="WordA",
            variety_scope="swangla_specific",
            consent_granted=True,
            village="TestV",
            contributor_display_name="Hidden",
            public_attribution_allowed=False,
        )
        v2 = vc.create(
            original_spelling="WordB",
            variety_scope="chamba_lahuli",
            consent_granted=True,
            village="OtherV",
        )
        s1 = sc.create(native_text="SentA", variety_scope="swangla_specific", consent_granted=True, village="TestV")
        fw.add_vocab(v1, session_id=ses)
        fw.add_vocab(v2, session_id=ses)
        fw.add_sentence(s1, session_id=ses)
        fw.update_vocab_status(v1.submission_id, "community_verified")

        assert len(fw.list_vocab(village="TestV")) == 1
        assert len(fw.list_vocab(variety_scope="chamba_lahuli")) == 1

        res_j = export_verified_vocabulary(fw, tmp_path / "ver.json", fmt="json")
        res_c = export_verified_vocabulary(fw, tmp_path / "ver.csv", fmt="csv")
        assert res_j["exported_count"] == 1
        assert res_c["exported_count"] == 1
        assert "Hidden" not in (tmp_path / "ver.json").read_text(encoding="utf-8")
        assert export_collection_json(fw.list_sentences(), tmp_path / "s.json").exists()
        assert export_collection_csv(fw.list_sentences(), tmp_path / "s.csv").exists()
