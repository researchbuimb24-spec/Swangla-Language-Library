"""Speaker profile registry with explicit consent and anonymous attribution."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from ..dictionary.models import VALID_VARIETY_SCOPES


class FieldworkError(ValueError):
    """Raised on invalid fieldwork records, missing consent, or duplicates."""


@dataclass
class SpeakerProfile:
    """Represents a consenting speaker contributor."""

    speaker_id: str
    variety_scope: str
    consent_granted: bool
    public_attribution_allowed: bool = False
    display_name: str | None = None
    village: str | None = None
    languages_spoken: list[str] | None = None
    notes: str = ""

    def validate(self) -> None:
        if not self.speaker_id or not self.speaker_id.strip():
            raise FieldworkError("speaker_id must be non-empty.")
        if self.variety_scope not in VALID_VARIETY_SCOPES:
            raise FieldworkError(f"Invalid variety_scope '{self.variety_scope}'.")
        if not self.consent_granted:
            raise FieldworkError(
                f"Speaker '{self.speaker_id}': explicit consent_granted=True is required."
            )

    def public_dict(self) -> dict[str, Any]:
        data = asdict(self)
        if not (self.public_attribution_allowed and self.display_name):
            data["display_name"] = "Anonymous speaker"
        return data


class SpeakerRegistry:
    """Manages registered consenting speakers without exposing private names."""

    def __init__(self) -> None:
        self._speakers: dict[str, SpeakerProfile] = {}

    def register(self, profile: SpeakerProfile) -> SpeakerProfile:
        profile.validate()
        if profile.speaker_id in self._speakers:
            raise FieldworkError(f"Duplicate speaker_id '{profile.speaker_id}'.")
        self._speakers[profile.speaker_id] = profile
        return profile

    def get(self, speaker_id: str) -> SpeakerProfile | None:
        return self._speakers.get(speaker_id)

    def list_public(self) -> list[dict[str, Any]]:
        return [s.public_dict() for s in self._speakers.values()]
