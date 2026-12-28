"""Speech dataset manifest builder (JSON/CSV) with honest ASR disclaimer."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from .recording_manager import RecordingManager
from .transcription import TranscriptionStore

ASR_MODEL_STATUS = "no_trained_model_available"


class SpeechDataset:
    """Builds audio-to-transcription manifests from consented recordings."""

    def __init__(
        self,
        recordings: RecordingManager,
        transcriptions: TranscriptionStore,
    ) -> None:
        self.recordings = recordings
        self.transcriptions = transcriptions

    def build_manifest(self) -> dict[str, Any]:
        items: list[dict[str, Any]] = []
        total_duration = 0.0
        for rec_pub in self.recordings.list_public():
            rec_id = rec_pub["recording_id"]
            txs = self.transcriptions.for_recording(rec_id)
            if not txs:
                continue
            total_duration += rec_pub["audio"]["duration_sec"]
            for tx in txs:
                items.append(
                    {
                        "recording_id": rec_id,
                        "audio_path": rec_pub["audio"]["path"],
                        "format": rec_pub["audio"]["format"],
                        "sample_rate_hz": rec_pub["audio"]["sample_rate_hz"],
                        "duration_sec": rec_pub["audio"]["duration_sec"],
                        "sha256": rec_pub["audio"]["sha256"],
                        "dialect": rec_pub["dialect"],
                        "speaker_attribution": rec_pub["speaker_display_name"],
                        "license": rec_pub["license"],
                        "orthographic_text": tx.orthographic_text,
                        "ipa_text": tx.ipa_text,
                        "translation_english": tx.translation_english,
                        "verification_status": tx.verification_status,
                    }
                )
        return {
            "asr_model_status": ASR_MODEL_STATUS,
            "asr_notice": (
                "No Swangla/Pattani automatic speech recognition (ASR) model has been "
                "trained or evaluated yet. Collect substantial consented audio before "
                "attempting ASR training."
            ),
            "utterance_count": len(items),
            "total_duration_sec": round(total_duration, 4),
            "items": items,
        }

    def export_json(self, output_path: Path | str) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(
            json.dumps(self.build_manifest(), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        return out

    def export_csv(self, output_path: Path | str) -> Path:
        manifest = self.build_manifest()
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        fields = (
            "recording_id",
            "audio_path",
            "format",
            "sample_rate_hz",
            "duration_sec",
            "sha256",
            "dialect",
            "speaker_attribution",
            "license",
            "orthographic_text",
            "ipa_text",
            "translation_english",
            "verification_status",
        )
        with out.open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=fields)
            writer.writeheader()
            for item in manifest["items"]:
                writer.writerow(item)
        return out
