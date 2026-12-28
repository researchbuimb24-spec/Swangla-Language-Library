"""Schema and validation rules for structured Swangla / Pattani corpus records."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ..dictionary.models import VALID_VERIFICATION_STATUSES

CORPUS_DATASETS: tuple[str, ...] = (
    "historical_sentences",
    "modern_sentences",
    "questions",
    "conversations",
    "proverbs",
    "songs",
    "folktales",
    "literature",
    "educational_texts",
)

# Neighbouring languages that MUST remain separated from Pattani/Manchad.
VALID_CORPUS_DIALECTS: tuple[str, ...] = (
    "general_manchati_pattani",
    "central_pattani",
    "eastern_pattani",
    "swangla_specific",
    "chamba_lahuli",
    "tinani_excluded",
    "bunan_excluded",
    "unknown",
)


class CorpusValidationError(ValueError):
    """Raised when a corpus record violates schema or dialect-separation rules."""


@dataclass
class CorpusRecord:
    """Standardized record shared across all 9 corpus datasets."""

    id: str
    original_text: str
    transliteration: str | None
    translation: str | None
    source_id: str | None
    dialect: str
    collection_date: str | None = None
    contributor_attribution: str | None = None
    license: str | None = None
    verification_status: str = "sourced_unverified"
    source_locator: str | None = None
    category: str | None = None
    notes: str = ""

    def validate(self) -> None:
        if not self.id or not self.id.strip():
            raise CorpusValidationError("CorpusRecord 'id' must be non-empty.")
        if not self.original_text or not self.original_text.strip():
            raise CorpusValidationError(f"Record '{self.id}': 'original_text' must be non-empty.")
        if self.dialect not in VALID_CORPUS_DIALECTS:
            raise CorpusValidationError(
                f"Record '{self.id}': invalid dialect '{self.dialect}'. "
                f"Allowed: {VALID_CORPUS_DIALECTS}."
            )
        if self.verification_status not in VALID_VERIFICATION_STATUSES:
            raise CorpusValidationError(
                f"Record '{self.id}': invalid verification_status '{self.verification_status}'."
            )
        if self.verification_status in {"documented", "community_verified", "sourced_unverified"}:
            if not self.source_id:
                raise CorpusValidationError(
                    f"Record '{self.id}': status '{self.verification_status}' requires 'source_id'."
                )

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "original_text": self.original_text,
            "transliteration": self.transliteration,
            "translation": self.translation,
            "source_id": self.source_id,
            "source_locator": self.source_locator,
            "dialect": self.dialect,
            "collection_date": self.collection_date,
            "contributor_attribution": self.contributor_attribution,
            "license": self.license,
            "verification_status": self.verification_status,
            "category": self.category,
            "notes": self.notes,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CorpusRecord":
        rec = cls(
            id=data.get("id", ""),
            original_text=data.get("original_text", ""),
            transliteration=data.get("transliteration"),
            translation=data.get("translation"),
            source_id=data.get("source_id"),
            dialect=data.get("dialect", "unknown"),
            collection_date=data.get("collection_date"),
            contributor_attribution=data.get("contributor_attribution"),
            license=data.get("license"),
            verification_status=data.get("verification_status", "unverified"),
            source_locator=data.get("source_locator"),
            category=data.get("category"),
            notes=data.get("notes") or "",
        )
        rec.validate()
        return rec
