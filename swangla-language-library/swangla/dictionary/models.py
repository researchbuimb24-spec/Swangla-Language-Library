"""Data models and validation rules for dictionary entries."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

VALID_VERIFICATION_STATUSES: tuple[str, ...] = (
    "documented",
    "community_verified",
    "sourced_unverified",
    "unverified",
    "ai_suggested",
)

SOURCED_STATUSES: frozenset[str] = frozenset(
    {"documented", "community_verified", "sourced_unverified"}
)

VALID_VARIETY_SCOPES: tuple[str, ...] = (
    "swangla_specific",
    "general_manchati_pattani",
    "central_pattani",
    "eastern_pattani",
    "chamba_lahuli",
    "unknown",
)


class EntryValidationError(ValueError):
    """Raised when a dictionary entry violates schema or provenance rules."""


@dataclass
class DictionaryEntry:
    """Represents a single traced lexical entry."""

    id: str
    headword: str
    original_transcription: str
    source_id: str | None = None
    source_locator: str | None = None
    english: str | None = None
    hindi: str | None = None
    pos: str | None = None
    ipa: str | None = None
    verification_status: str = "sourced_unverified"
    variety_scope: str = "general_manchati_pattani"
    dialect_notes: str = ""
    variants: list[str] = field(default_factory=list)
    verified_by: str | None = None

    def validate(self) -> None:
        """Validate entry invariants; raises ``EntryValidationError`` on failure."""
        if not isinstance(self.id, str) or not self.id.strip():
            raise EntryValidationError("Entry 'id' must be a non-empty string.")
        if not isinstance(self.headword, str) or not self.headword.strip():
            raise EntryValidationError(
                f"Entry '{self.id}': 'headword' must be a non-empty string."
            )
        if (
            not isinstance(self.original_transcription, str)
            or not self.original_transcription.strip()
        ):
            raise EntryValidationError(
                f"Entry '{self.id}': 'original_transcription' must be a non-empty string."
            )
        if self.verification_status not in VALID_VERIFICATION_STATUSES:
            raise EntryValidationError(
                f"Entry '{self.id}': invalid verification_status "
                f"'{self.verification_status}'. Must be one of {VALID_VERIFICATION_STATUSES}."
            )
        if self.variety_scope not in VALID_VARIETY_SCOPES:
            raise EntryValidationError(
                f"Entry '{self.id}': invalid variety_scope "
                f"'{self.variety_scope}'. Must be one of {VALID_VARIETY_SCOPES}."
            )
        if self.verification_status in SOURCED_STATUSES:
            if not self.source_id or not self.source_id.strip():
                raise EntryValidationError(
                    f"Entry '{self.id}': status '{self.verification_status}' requires 'source_id'."
                )
            if not self.source_locator or not self.source_locator.strip():
                raise EntryValidationError(
                    f"Entry '{self.id}': status '{self.verification_status}' requires 'source_locator'."
                )
        if not isinstance(self.variants, list) or not all(
            isinstance(v, str) for v in self.variants
        ):
            raise EntryValidationError(
                f"Entry '{self.id}': 'variants' must be a list of strings."
            )

    def to_dict(self) -> dict[str, Any]:
        """Serialize entry to a JSON-compatible dictionary."""
        return {
            "id": self.id,
            "headword": self.headword,
            "english": self.english,
            "hindi": self.hindi,
            "pos": self.pos,
            "original_transcription": self.original_transcription,
            "ipa": self.ipa,
            "source_id": self.source_id,
            "source_locator": self.source_locator,
            "verification_status": self.verification_status,
            "variety_scope": self.variety_scope,
            "dialect_notes": self.dialect_notes,
            "variants": list(self.variants),
            "verified_by": self.verified_by,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DictionaryEntry":
        """Create and validate a ``DictionaryEntry`` from a dictionary."""
        if not isinstance(data, dict):
            raise EntryValidationError("Entry payload must be a JSON object.")
        entry = cls(
            id=data.get("id", ""),
            headword=data.get("headword", ""),
            original_transcription=data.get("original_transcription", ""),
            source_id=data.get("source_id"),
            source_locator=data.get("source_locator"),
            english=data.get("english"),
            hindi=data.get("hindi"),
            pos=data.get("pos"),
            ipa=data.get("ipa"),
            verification_status=data.get("verification_status", "unverified"),
            variety_scope=data.get("variety_scope", "unknown"),
            dialect_notes=data.get("dialect_notes") or "",
            variants=list(data.get("variants") or []),
            verified_by=data.get("verified_by"),
        )
        entry.validate()
        return entry
