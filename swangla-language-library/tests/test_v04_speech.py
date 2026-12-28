"""Tests for v0.4.0 speech and pronunciation modules (WAV + FLAC)."""

from __future__ import annotations

import struct
import wave
from pathlib import Path

import pytest

from swangla.speech import (
    ASR_MODEL_STATUS,
    AudioError,
    AudioManager,
    PhonemeAnnotator,
    PronunciationRef,
    PronunciationReference,
    RecordingConsentError,
    RecordingManager,
    SpeechDataset,
    TranscriptionRecord,
    TranscriptionStore,
)


def _write_wav(path: Path, sample_rate: int = 16000, frames: int = 1600) -> None:
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(b"\x00\x00" * frames)


def _write_minimal_flac(path: Path, sample_rate: int = 44100, channels: int = 2, bps: int = 16, samples: int = 44100) -> None:
    streaminfo = bytearray(34)
    packed = (
        ((sample_rate & 0xFFFFF) << 44)
        | (((channels - 1) & 0x7) << 41)
        | (((bps - 1) & 0x1F) << 36)
        | (samples & 0xFFFFFFFFF)
    )
    streaminfo[10:18] = struct.pack(">Q", packed)
    header = bytes([0x80, 0x00, 0x00, 34])  # last-metadata-block flag + type 0 + len 34
    path.write_bytes(b"fLaC" + header + bytes(streaminfo))


def test_audio_manager_wav_and_flac(tmp_path: Path) -> None:
    wav_path = tmp_path / "sample.wav"
    flac_path = tmp_path / "sample.flac"
    bad_path = tmp_path / "sample.mp3"
    _write_wav(wav_path, sample_rate=16000, frames=8000)
    _write_minimal_flac(flac_path, sample_rate=44100, channels=2, bps=16, samples=44100)
    bad_path.write_bytes(b"not-supported")

    am = AudioManager()
    wm = am.inspect(wav_path)
    assert wm.format == "wav"
    assert wm.sample_rate_hz == 16000
    assert wm.channels == 1
    assert wm.bits_per_sample == 16
    assert wm.duration_sec == 0.5
    assert len(wm.sha256) == 64

    fm = am.inspect(flac_path)
    assert fm.format == "flac"
    assert fm.sample_rate_hz == 44100
    assert fm.channels == 2
    assert fm.bits_per_sample == 16
    assert fm.duration_sec == 1.0

    with pytest.raises(AudioError):
        am.inspect(bad_path)


def test_consent_phonemes_pronunciation_and_dataset(tmp_path: Path) -> None:
    wav_path = tmp_path / "ti.wav"
    _write_wav(wav_path)

    rm = RecordingManager()
    with pytest.raises(RecordingConsentError):
        rm.register(
            recording_id="REC-0",
            audio_path=wav_path,
            dialect="swangla_specific",
            speaker_id="spk-1",
            consent_granted=False,
        )

    rec = rm.register(
        recording_id="REC-1",
        audio_path=wav_path,
        dialect="swangla_specific",
        speaker_id="spk-1",
        consent_granted=True,
        public_attribution_allowed=False,
        speaker_display_name="Hidden Name",
    )
    assert rec.public_dict()["speaker_display_name"] == "Anonymous speaker"

    pa = PhonemeAnnotator()
    ann1 = pa.add(audio_id="REC-1", start_sec=0.0, end_sec=0.05, ipa_segment="t̪", annotator_id="a1")
    ann2 = pa.add(audio_id="REC-1", start_sec=0.05, end_sec=0.1, ipa_segment="x", annotator_id="a1")
    assert ann1.in_phoible_ra1778 is True
    assert ann2.in_phoible_ra1778 is False

    pr = PronunciationReference()
    assert pr.lookup("lae-lsi-m-0054")["status"] == "no_audio_recorded_yet"
    pr.register(PronunciationRef(entry_id="lae-lsi-m-0054", headword="Ti", recording_id="REC-1"))
    assert pr.lookup("lae-lsi-m-0054")["status"] == "available"

    txs = TranscriptionStore()
    txs.add(
        TranscriptionRecord(
            transcription_id="TX-1",
            recording_id="REC-1",
            orthographic_text="Ti",
            translation_english="Water",
            annotator_id="a1",
            verification_status="community_verified",
        )
    )
    ds = SpeechDataset(rm, txs)
    manifest = ds.build_manifest()
    assert manifest["asr_model_status"] == ASR_MODEL_STATUS == "no_trained_model_available"
    assert manifest["utterance_count"] == 1
    assert ds.export_json(tmp_path / "m.json").exists()
    assert ds.export_csv(tmp_path / "m.csv").exists()
