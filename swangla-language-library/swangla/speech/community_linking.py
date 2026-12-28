"""Audio-linked community collection extending swangla.speech (no ASR claims)."""

from __future__ import annotations

import csv
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from .audio_manager import AudioManager, AudioMetadata
from .recording_manager import RecordingConsentError
from .speech_dataset import ASR_MODEL_STATUS

PRONUNCIATION_SCORING_STATUS = "not_implemented"
VALID_TARGET_TYPES = frozenset({"dictionary_entry", "sentence"})
VALID_REVIEW_STATUSES = frozenset({"pending_review", "approved", "rejected", "needs_re_recording"})


@dataclass
class AudioLinkRecord:
    """Links a consented audio file to a dictionary entry or sentence ID."""

    link_id: str
    target_type: str
    target_id: str
    audio: AudioMetadata
    variety_scope: str
    speaker_id: str
    consent_granted: bool
    public_attribution_allowed: bool = False
    speaker_display_name: str | None = None
    noise_level: str | None = None
    clipping_detected: bool | None = None
    quality_rating: str | None = None
    review_status: str = "pending_review"
    reviewer_comment: str | None = None
    license: str = "CC BY 4.0"

    def public_dict(self) -> dict[str, Any]:
        data = asdict(self)
        if not (self.public_attribution_allowed and self.speaker_display_name):
            data["speaker_display_name"] = "Anonymous contributor"
        return data


class AudioLinkManager:
    """Manages audio links to dictionary entries/sentences with consent & quality metadata."""

    def __init__(self) -> None:
        self.audio_manager = AudioManager()
        self._links: dict[str, AudioLinkRecord] = {}

    def count(self) -> int:
        return len(self._links)

    def link(
        self,
        *,
        link_id: str,
        target_type: str,
        target_id: str,
        audio_path: Path | str,
        variety_scope: str,
        speaker_id: str,
        consent_granted: bool,
        public_attribution_allowed: bool = False,
        speaker_display_name: str | None = None,
        noise_level: str | None = None,
        clipping_detected: bool | None = None,
        quality_rating: str | None = None,
        license_name: str = "CC BY 4.0",
    ) -> AudioLinkRecord:
        if target_type not in VALID_TARGET_TYPES:
            raise ValueError(f"Invalid target_type '{target_type}'.")
        if not consent_granted:
            raise RecordingConsentError(
                f"Audio link '{link_id}' requires explicit speaker consent_granted=True."
            )
        if link_id in self._links:
            raise ValueError(f"Duplicate link_id '{link_id}'.")
        meta = self.audio_manager.inspect(audio_path)
        rec = AudioLinkRecord(
            link_id=link_id,
            target_type=target_type,
            target_id=target_id,
            audio=meta,
            variety_scope=variety_scope,
            speaker_id=speaker_id,
            consent_granted=consent_granted,
            public_attribution_allowed=public_attribution_allowed,
            speaker_display_name=speaker_display_name,
            noise_level=noise_level,
            clipping_detected=clipping_detected,
            quality_rating=quality_rating,
            license=license_name,
        )
        self._links[link_id] = rec
        return rec

    def set_review_status(self, link_id: str, status: str, *, comment: str | None = None) -> None:
        if status not in VALID_REVIEW_STATUSES:
            raise ValueError(f"Invalid review_status '{status}'.")
        if link_id not in self._links:
            raise KeyError(f"Unknown link_id '{link_id}'.")
        self._links[link_id].review_status = status
        self._links[link_id].reviewer_comment = comment

    def for_target(self, target_type: str, target_id: str) -> list[dict[str, Any]]:
        return [
            r.public_dict()
            for r in self._links.values()
            if r.target_type == target_type and r.target_id == target_id
        ]

    def export_manifest_json(self, output_path: Path | str) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "asr_model_status": ASR_MODEL_STATUS,
            "pronunciation_scoring_status": PRONUNCIATION_SCORING_STATUS,
            "link_count": len(self._links),
            "links": [r.public_dict() for r in self._links.values()],
        }
        out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return out

    def export_manifest_csv(self, output_path: Path | str) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        fields = (
            "link_id",
            "target_type",
            "target_id",
            "format",
            "sample_rate_hz",
            "duration_sec",
            "sha256",
            "variety_scope",
            "speaker_attribution",
            "noise_level",
            "clipping_detected",
            "quality_rating",
            "review_status",
            "license",
        )
        with out.open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=fields)
            writer.writeheader()
            for r in self._links.values():
                pub = r.public_dict()
                writer.writerow(
                    {
                        "link_id": pub["link_id"],
                        "target_type": pub["target_type"],
                        "target_id": pub["target_id"],
                        "format": pub["audio"]["format"],
                        "sample_rate_hz": pub["audio"]["sample_rate_hz"],
                        "duration_sec": pub["audio"]["duration_sec"],
                        "sha256": pub["audio"]["sha256"],
                        "variety_scope": pub["variety_scope"],
                        "speaker_attribution": pub["speaker_display_name"],
                        "noise_level": pub["noise_level"],
                        "clipping_detected": pub["clipping_detected"],
                        "quality_rating": pub["quality_rating"],
                        "review_status": pub["review_status"],
                        "license": pub["license"],
                    }
                )
        return out
