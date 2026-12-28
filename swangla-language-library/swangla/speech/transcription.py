"""Audio-to-transcription record management."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from ..dictionary.models import VALID_VERIFICATION_STATUSES


@dataclass
class TranscriptionRecord:
    """Orthographic and/or IPA transcription tied to a recording ID."""

    transcription_id: str
    recording_id: str
    orthographic_text: str
    ipa_text: str | None = None
    translation_english: str | None = None
    annotator_id: str = "unknown"
    verification_status: str = "unverified"

    def validate(self) -> None:
        if not self.orthographic_text.strip():
            raise ValueError("orthographic_text must be non-empty.")
        if self.verification_status not in VALID_VERIFICATION_STATUSES:
            raise ValueError(f"Invalid verification_status: {self.verification_status}")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class TranscriptionStore:
    """In-memory collection of transcription records for dataset construction."""

    def __init__(self) -> None:
        self._items: dict[str, TranscriptionRecord] = {}

    def add(self, record: TranscriptionRecord) -> None:
        record.validate()
        if record.transcription_id in self._items:
            raise ValueError(f"Duplicate transcription_id: {record.transcription_id}")
        self._items[record.transcription_id] = record

    def for_recording(self, recording_id: str) -> list[TranscriptionRecord]:
        return [r for r in self._items.values() if r.recording_id == recording_id]

    def all(self) -> list[TranscriptionRecord]:
        return list(self._items.values())
