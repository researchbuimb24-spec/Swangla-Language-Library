"""Sentence field collection keeping missing fields explicitly missing."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any

from ..dictionary.models import VALID_VARIETY_SCOPES, VALID_VERIFICATION_STATUSES
from ..unicode_utils import normalize_nfc
from .speaker_registry import FieldworkError
from .vocabulary_collector import _opt_str


@dataclass
class SentenceSubmission:
    """Community or fieldworker sentence submission."""

    submission_id: str
    native_text: str
    variety_scope: str
    consent_granted: bool
    roman_transliteration: str | None = None
    devanagari: str | None = None
    english_translation: str | None = None
    hindi_translation: str | None = None
    village: str | None = None
    speaker_id: str | None = None
    contributor_display_name: str | None = None
    public_attribution_allowed: bool = False
    source_note: str | None = None
    collection_date: str | None = None
    license: str = "CC BY 4.0"
    permission_note: str | None = None
    verification_status: str = "unverified"
    created_at: str | None = None

    def validate(self) -> None:
        if not self.submission_id.strip():
            raise FieldworkError("submission_id must be non-empty.")
        if not self.native_text or not self.native_text.strip():
            raise FieldworkError("native_text must be non-empty.")
        if self.variety_scope not in VALID_VARIETY_SCOPES:
            raise FieldworkError(f"Invalid variety_scope '{self.variety_scope}'.")
        if self.verification_status not in VALID_VERIFICATION_STATUSES:
            raise FieldworkError(f"Invalid verification_status '{self.verification_status}'.")
        if self.verification_status in {"community_verified", "documented"}:
            raise FieldworkError(
                "New sentence submissions cannot enter directly as 'community_verified' or 'documented'."
            )
        if not self.consent_granted:
            raise FieldworkError(
                f"Sentence '{self.submission_id}': explicit consent_granted=True is required."
            )

    def public_dict(self) -> dict[str, Any]:
        data = asdict(self)
        if not (self.public_attribution_allowed and self.contributor_display_name):
            data["contributor_display_name"] = "Anonymous contributor"
        return data


class SentenceCollector:
    """Validates and creates field sentence submissions."""

    def __init__(self) -> None:
        self._seq = 0

    def create(
        self,
        *,
        native_text: str,
        variety_scope: str,
        consent_granted: bool,
        submission_id: str | None = None,
        roman_transliteration: str | None = None,
        devanagari: str | None = None,
        english_translation: str | None = None,
        hindi_translation: str | None = None,
        village: str | None = None,
        speaker_id: str | None = None,
        contributor_display_name: str | None = None,
        public_attribution_allowed: bool = False,
        source_note: str | None = None,
        collection_date: str | None = None,
        license_name: str = "CC BY 4.0",
        permission_note: str | None = None,
        verification_status: str = "unverified",
    ) -> SentenceSubmission:
        self._seq += 1
        sid = submission_id or f"FWS-{self._seq:06d}"
        sub = SentenceSubmission(
            submission_id=sid,
            native_text=normalize_nfc(native_text),
            variety_scope=variety_scope,
            consent_granted=consent_granted,
            roman_transliteration=_opt_str(roman_transliteration),
            devanagari=_opt_str(devanagari),
            english_translation=_opt_str(english_translation),
            hindi_translation=_opt_str(hindi_translation),
            village=_opt_str(village),
            speaker_id=_opt_str(speaker_id),
            contributor_display_name=_opt_str(contributor_display_name),
            public_attribution_allowed=public_attribution_allowed,
            source_note=_opt_str(source_note),
            collection_date=_opt_str(collection_date),
            license=license_name,
            permission_note=_opt_str(permission_note),
            verification_status=verification_status,
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        sub.validate()
        return sub
