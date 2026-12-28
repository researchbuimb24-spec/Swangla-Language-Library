"""Vocabulary field collection keeping missing fields explicitly missing."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any

from ..dictionary.models import VALID_VARIETY_SCOPES, VALID_VERIFICATION_STATUSES
from ..unicode_utils import normalize_nfc
from .speaker_registry import FieldworkError


def _opt_str(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = normalize_nfc(value)
    return cleaned if cleaned else None


@dataclass
class VocabSubmission:
    """Community or fieldworker vocabulary submission.

    Missing optional fields remain ``None`` and are never auto-populated.
    """

    submission_id: str
    original_spelling: str
    variety_scope: str
    consent_granted: bool
    roman_transliteration: str | None = None
    devanagari: str | None = None
    english: str | None = None
    hindi: str | None = None
    pos: str | None = None
    example_sentence: str | None = None
    example_translation: str | None = None
    village: str | None = None
    speaker_pronunciation: str | None = None
    speaker_id: str | None = None
    contributor_display_name: str | None = None
    public_attribution_allowed: bool = False
    source_note: str | None = None
    collection_date: str | None = None
    license: str = "CC BY 4.0"
    permission_note: str | None = None
    speaker_reported_note: str = ""
    verification_status: str = "unverified"
    created_at: str | None = None

    def validate(self) -> None:
        if not self.submission_id.strip():
            raise FieldworkError("submission_id must be non-empty.")
        if not self.original_spelling or not self.original_spelling.strip():
            raise FieldworkError("original_spelling must be non-empty.")
        if self.variety_scope not in VALID_VARIETY_SCOPES:
            raise FieldworkError(f"Invalid variety_scope '{self.variety_scope}'.")
        if self.verification_status not in VALID_VERIFICATION_STATUSES:
            raise FieldworkError(f"Invalid verification_status '{self.verification_status}'.")
        if self.verification_status in {"community_verified", "documented"}:
            raise FieldworkError(
                "New field submissions cannot enter directly as 'community_verified' or 'documented'."
            )
        if not self.consent_granted:
            raise FieldworkError(
                f"Submission '{self.submission_id}': explicit consent_granted=True is required."
            )

    def public_dict(self) -> dict[str, Any]:
        data = asdict(self)
        if not (self.public_attribution_allowed and self.contributor_display_name):
            data["contributor_display_name"] = "Anonymous contributor"
        return data


class VocabularyCollector:
    """Validates and collects field vocabulary submissions."""

    def __init__(self) -> None:
        self._seq = 0

    def create(
        self,
        *,
        original_spelling: str,
        variety_scope: str,
        consent_granted: bool,
        submission_id: str | None = None,
        roman_transliteration: str | None = None,
        devanagari: str | None = None,
        english: str | None = None,
        hindi: str | None = None,
        pos: str | None = None,
        example_sentence: str | None = None,
        example_translation: str | None = None,
        village: str | None = None,
        speaker_pronunciation: str | None = None,
        speaker_id: str | None = None,
        contributor_display_name: str | None = None,
        public_attribution_allowed: bool = False,
        source_note: str | None = None,
        collection_date: str | None = None,
        license_name: str = "CC BY 4.0",
        permission_note: str | None = None,
        speaker_reported_note: str = "",
        verification_status: str = "unverified",
    ) -> VocabSubmission:
        self._seq += 1
        sid = submission_id or f"FWV-{self._seq:06d}"
        sub = VocabSubmission(
            submission_id=sid,
            original_spelling=normalize_nfc(original_spelling),
            variety_scope=variety_scope,
            consent_granted=consent_granted,
            roman_transliteration=_opt_str(roman_transliteration),
            devanagari=_opt_str(devanagari),
            english=_opt_str(english),
            hindi=_opt_str(hindi),
            pos=_opt_str(pos),
            example_sentence=_opt_str(example_sentence),
            example_translation=_opt_str(example_translation),
            village=_opt_str(village),
            speaker_pronunciation=_opt_str(speaker_pronunciation),
            speaker_id=_opt_str(speaker_id),
            contributor_display_name=_opt_str(contributor_display_name),
            public_attribution_allowed=public_attribution_allowed,
            source_note=_opt_str(source_note),
            collection_date=_opt_str(collection_date),
            license=license_name,
            permission_note=_opt_str(permission_note),
            speaker_reported_note=speaker_reported_note,
            verification_status=verification_status,
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        sub.validate()
        return sub
