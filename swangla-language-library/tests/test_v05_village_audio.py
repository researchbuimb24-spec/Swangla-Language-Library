"""Tests for v0.5.0 village research and audio-linked community collection."""

from __future__ import annotations

import wave
from pathlib import Path

import pytest

from swangla.fieldwork import FieldworkSessionManager, VocabularyCollector
from swangla.research import VillageDialectResearch
from swangla.speech import (
    ASR_MODEL_STATUS,
    AudioLinkManager,
    PRONUNCIATION_SCORING_STATUS,
    RecordingConsentError,
)


def _make_wav(path: Path) -> None:
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(16000)
        wf.writeframes(b"\x00\x00" * 1600)


def test_village_research_and_dialect_separation(tmp_path: Path) -> None:
    db = tmp_path / "fw.db"
    vc = VocabularyCollector()
    with FieldworkSessionManager(db) as fw:
        fw.add_vocab(vc.create(original_spelling="Ti", variety_scope="swangla_specific", village="VillageA", english="Water", consent_granted=True))
        fw.add_vocab(vc.create(original_spelling="Tii", variety_scope="general_manchati_pattani", village="VillageB", english="Water", consent_granted=True))

    vdr = VillageDialectResearch(fieldwork_db_path=str(db))
    vs = vdr.village_stats()
    assert vs["vocab_by_village"] == {"VillageA": 1, "VillageB": 1}
    assert len(vdr.filter_by_village("VillageA")["vocabulary"]) == 1

    cmp = vdr.historical_vs_contemporary("Water")
    assert len(cmp["historical_forms"]) == 2
    assert len(cmp["contemporary_submissions"]) == 2

    alt = vdr.alternative_spellings_by_gloss()
    assert "water" in alt and len(alt["water"]) == 2


def test_audio_link_manager_consent_quality_and_exports(tmp_path: Path) -> None:
    wav = tmp_path / "word.wav"
    _make_wav(wav)

    alm = AudioLinkManager()
    with pytest.raises(RecordingConsentError):
        alm.link(
            link_id="L-0",
            target_type="dictionary_entry",
            target_id="lae-lsi-m-0054",
            audio_path=wav,
            variety_scope="general_manchati_pattani",
            speaker_id="sp-1",
            consent_granted=False,
        )

    alm.link(
        link_id="L-1",
        target_type="dictionary_entry",
        target_id="lae-lsi-m-0054",
        audio_path=wav,
        variety_scope="swangla_specific",
        speaker_id="sp-1",
        consent_granted=True,
        public_attribution_allowed=False,
        speaker_display_name="Secret Name",
        noise_level="low",
        clipping_detected=False,
        quality_rating="good",
    )
    alm.set_review_status("L-1", "approved", comment="Clear recording.")
    found = alm.for_target("dictionary_entry", "lae-lsi-m-0054")
    assert len(found) == 1
    assert found[0]["speaker_display_name"] == "Anonymous contributor"
    assert found[0]["review_status"] == "approved"

    mj = tmp_path / "audio_links.json"
    mc = tmp_path / "audio_links.csv"
    alm.export_manifest_json(mj)
    alm.export_manifest_csv(mc)
    content = mj.read_text(encoding="utf-8")
    assert ASR_MODEL_STATUS in content
    assert PRONUNCIATION_SCORING_STATUS in content
    assert "Secret Name" not in content
    assert mc.exists()
