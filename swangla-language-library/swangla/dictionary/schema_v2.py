"""Extended Phase 2 vocabulary record schema compatible with Phase 1 entries."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .categories import VALID_CATEGORY_SLUGS
from .models import (
    DictionaryEntry,
    EntryValidationError,
    SOURCED_STATUSES,
    VALID_VARIETY_SCOPES,
    VALID_VERIFICATION_STATUSES,
)


def format_swg_id(sequence_number: int) -> str:
    """Format a new expansion entry ID in ``SWG-000001`` style."""
    if sequence_number < 1:
        raise ValueError("sequence_number must be >= 1")
    return f"SWG-{sequence_number:06d}"


@dataclass
class VocabRecord:
    """Full Phase 2 vocabulary record supporting 400K+ scalable storage.

    Existing Phase 1 entries keep their original ``lae-lsi-*`` IDs and
    provenance verbatim when converted via :meth:`from_entry`.
    """

    id: str
    headword: str
    original_transcription: str
    roman_transliteration: str | None = None
    devanagari: str | None = None
    ipa: str | None = None
    english: str | None = None
    hindi: str | None = None
    pos: str | None = None
    semantic_category: str | None = None
    gender: str | None = None
    singular_form: str | None = None
    plural_form: str | None = None
    example_sentence: str | None = None
    example_translation: str | None = None
    dialect_info: str | None = None
    village_origin: str | None = None
    source_id: str | None = None
    source_locator: str | None = None
    license: str | None = None
    verification_status: str = "sourced_unverified"
    variety_scope: str = "general_manchati_pattani"
    dialect_notes: str = ""
    variants: list[str] = field(default_factory=list)
    verified_by: str | None = None

    def validate(self) -> None:
        if not isinstance(self.id, str) or not self.id.strip():
            raise EntryValidationError("VocabRecord 'id' must be non-empty.")
        if not isinstance(self.headword, str) or not self.headword.strip():
            raise EntryValidationError(f"Record '{self.id}': 'headword' must be non-empty.")
        if not isinstance(self.original_transcription, str) or not self.original_transcription.strip():
            raise EntryValidationError(
                f"Record '{self.id}': 'original_transcription' must be non-empty."
            )
        if self.verification_status not in VALID_VERIFICATION_STATUSES:
            raise EntryValidationError(
                f"Record '{self.id}': invalid verification_status '{self.verification_status}'."
            )
        if self.variety_scope not in VALID_VARIETY_SCOPES:
            raise EntryValidationError(
                f"Record '{self.id}': invalid variety_scope '{self.variety_scope}'."
            )
        if self.semantic_category is not None and self.semantic_category not in VALID_CATEGORY_SLUGS:
            raise EntryValidationError(
                f"Record '{self.id}': unknown semantic_category '{self.semantic_category}'."
            )
        if self.verification_status in SOURCED_STATUSES:
            if not self.source_id or not self.source_locator:
                raise EntryValidationError(
                    f"Record '{self.id}': status '{self.verification_status}' "
                    "requires 'source_id' and 'source_locator'."
                )

    @classmethod
    def from_entry(
        cls,
        entry: DictionaryEntry,
        *,
        license_name: str | None = None,
        semantic_category: str | None = None,
    ) -> "VocabRecord":
        """Losslessly upgrade a Phase 1 ``DictionaryEntry`` without altering provenance."""
        dialect_label = {
            "general_manchati_pattani": "Manchāṭī / Paṭnī (general, Pattan Valley)",
            "chamba_lahuli": "Chamba Lāhuḷī (cham1308)",
            "central_pattani": "Central Pattani (cent2002)",
            "eastern_pattani": "Eastern Pattani (east2348)",
            "swangla_specific": "Swangla community-attested",
            "unknown": "Unknown dialect scope",
        }.get(entry.variety_scope, entry.variety_scope)
        return cls(
            id=entry.id,
            headword=entry.headword,
            original_transcription=entry.original_transcription,
            roman_transliteration=entry.original_transcription,
            devanagari=None,
            ipa=entry.ipa,
            english=entry.english,
            hindi=entry.hindi,
            pos=entry.pos,
            semantic_category=semantic_category,
            dialect_info=dialect_label,
            source_id=entry.source_id,
            source_locator=entry.source_locator,
            license=license_name,
            verification_status=entry.verification_status,
            variety_scope=entry.variety_scope,
            dialect_notes=entry.dialect_notes,
            variants=list(entry.variants),
            verified_by=entry.verified_by,
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "VocabRecord":
        rec = cls(
            id=data.get("id", ""),
            headword=data.get("headword", ""),
            original_transcription=data.get("original_transcription") or data.get("headword", ""),
            roman_transliteration=data.get("roman_transliteration"),
            devanagari=data.get("devanagari"),
            ipa=data.get("ipa"),
            english=data.get("english"),
            hindi=data.get("hindi"),
            pos=data.get("pos"),
            semantic_category=data.get("semantic_category"),
            gender=data.get("gender"),
            singular_form=data.get("singular_form"),
            plural_form=data.get("plural_form"),
            example_sentence=data.get("example_sentence"),
            example_translation=data.get("example_translation"),
            dialect_info=data.get("dialect_info"),
            village_origin=data.get("village_origin"),
            source_id=data.get("source_id"),
            source_locator=data.get("source_locator"),
            license=data.get("license"),
            verification_status=data.get("verification_status", "unverified"),
            variety_scope=data.get("variety_scope", "unknown"),
            dialect_notes=data.get("dialect_notes") or "",
            variants=list(data.get("variants") or []),
            verified_by=data.get("verified_by"),
        )
        rec.validate()
        return rec

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "headword": self.headword,
            "original_transcription": self.original_transcription,
            "roman_transliteration": self.roman_transliteration,
            "devanagari": self.devanagari,
            "ipa": self.ipa,
            "english": self.english,
            "hindi": self.hindi,
            "pos": self.pos,
            "semantic_category": self.semantic_category,
            "gender": self.gender,
            "singular_form": self.singular_form,
            "plural_form": self.plural_form,
            "example_sentence": self.example_sentence,
            "example_translation": self.example_translation,
            "dialect_info": self.dialect_info,
            "village_origin": self.village_origin,
            "source_id": self.source_id,
            "source_locator": self.source_locator,
            "license": self.license,
            "verification_status": self.verification_status,
            "variety_scope": self.variety_scope,
            "dialect_notes": self.dialect_notes,
            "variants": list(self.variants),
            "verified_by": self.verified_by,
        }
