"""Native-speaker recording manager enforcing consent and privacy rules."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from ..dictionary.models import VALID_VARIETY_SCOPES
from .audio_manager import AudioManager, AudioMetadata


class RecordingConsentError(ValueError):
    """Raised when registering a recording without explicit speaker consent."""


@dataclass
class RecordingRecord:
    """Native-speaker recording record with consent & privacy metadata."""

    recording_id: str
    audio: AudioMetadata
    dialect: str
    speaker_id: str
    consent_granted: bool
    public_attribution_allowed: bool
    speaker_display_name: str | None = None
    village_origin: str | None = None
    license: str = "CC BY 4.0"

    def public_dict(self) -> dict[str, Any]:
        data = asdict(self)
        if not (self.public_attribution_allowed and self.speaker_display_name):
            data["speaker_display_name"] = "Anonymous speaker"
        return data


class RecordingManager:
    """Registers and validates WAV/FLAC native-speaker recordings."""

    def __init__(self) -> None:
        self.audio_manager = AudioManager()
        self._records: dict[str, RecordingRecord] = {}

    def register(
        self,
        *,
        recording_id: str,
        audio_path: Path | str,
        dialect: str,
        speaker_id: str,
        consent_granted: bool,
        public_attribution_allowed: bool = False,
        speaker_display_name: str | None = None,
        village_origin: str | None = None,
        license_name: str = "CC BY 4.0",
    ) -> RecordingRecord:
        if not consent_granted:
            raise RecordingConsentError(
                f"Recording '{recording_id}' cannot be registered without consent_granted=True."
            )
        if dialect not in VALID_VARIETY_SCOPES:
            raise ValueError(f"Invalid dialect '{dialect}'.")
        if recording_id in self._records:
            raise ValueError(f"Duplicate recording_id '{recording_id}'.")
        meta = self.audio_manager.inspect(audio_path)
        rec = RecordingRecord(
            recording_id=recording_id,
            audio=meta,
            dialect=dialect,
            speaker_id=speaker_id,
            consent_granted=consent_granted,
            public_attribution_allowed=public_attribution_allowed,
            speaker_display_name=speaker_display_name,
            village_origin=village_origin,
            license=license_name,
        )
        self._records[recording_id] = rec
        return rec

    def get(self, recording_id: str) -> RecordingRecord | None:
        return self._records.get(recording_id)

    def list_public(self) -> list[dict[str, Any]]:
        return [r.public_dict() for r in self._records.values()]
