"""Pronunciation reference registry linking lexical entries to verified audio."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass
class PronunciationRef:
    """Reference linking a dictionary entry ID to a native-speaker recording."""

    entry_id: str
    headword: str
    recording_id: str
    ipa: str | None = None
    variety_scope: str = "swangla_specific"
    verification_status: str = "community_verified"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class PronunciationReference:
    """Manages verified audio pronunciation references (no synthetic audio)."""

    def __init__(self) -> None:
        self._refs: dict[str, list[PronunciationRef]] = {}

    def register(self, ref: PronunciationRef) -> None:
        self._refs.setdefault(ref.entry_id, []).append(ref)

    def lookup(self, entry_id: str) -> dict[str, Any]:
        items = self._refs.get(entry_id, [])
        if not items:
            return {
                "entry_id": entry_id,
                "status": "no_audio_recorded_yet",
                "references": [],
            }
        return {
            "entry_id": entry_id,
            "status": "available",
            "references": [r.to_dict() for r in items],
        }
