"""Verification status transitions and anti-hallucination safeguards."""

from __future__ import annotations

from .models import (
    DictionaryEntry,
    VALID_VERIFICATION_STATUSES,
)

PROMOTED_STATUSES: frozenset[str] = frozenset({"documented", "community_verified"})


class VerificationError(ValueError):
    """Raised when an invalid or unsafe verification transition is attempted."""


def transition_status(
    entry: DictionaryEntry,
    new_status: str,
    *,
    reviewer: str | None = None,
    source_id: str | None = None,
    source_locator: str | None = None,
    allow_manual_review: bool = False,
) -> DictionaryEntry:
    """Safely update an entry's verification status.

    Rules:
    - ``ai_suggested`` entries can NEVER be automatically promoted to
      ``documented`` or ``community_verified``. Even with manual review,
      they must first be traced to a real source (moving to
      ``sourced_unverified``) or marked ``unverified``.
    - Promoting to ``documented`` or ``community_verified`` requires
      ``source_id``, ``source_locator``, and ``reviewer``.
    """
    if new_status not in VALID_VERIFICATION_STATUSES:
        raise VerificationError(
            f"Invalid target status '{new_status}'. "
            f"Allowed: {VALID_VERIFICATION_STATUSES}."
        )

    current = entry.verification_status
    if current == "ai_suggested" and new_status in PROMOTED_STATUSES:
        raise VerificationError(
            f"Entry '{entry.id}' is 'ai_suggested' and cannot be promoted directly "
            f"to '{new_status}'. Trace it to a primary source and move it to "
            "'sourced_unverified' first."
        )

    if current == "ai_suggested" and new_status == "sourced_unverified":
        if not allow_manual_review:
            raise VerificationError(
                f"Entry '{entry.id}' requires allow_manual_review=True to move "
                "from 'ai_suggested' to 'sourced_unverified'."
            )
        if not (source_id or entry.source_id) or not (source_locator or entry.source_locator):
            raise VerificationError(
                f"Entry '{entry.id}' needs both source_id and source_locator "
                "before becoming 'sourced_unverified'."
            )

    if new_status in PROMOTED_STATUSES:
        eff_source = source_id or entry.source_id
        eff_locator = source_locator or entry.source_locator
        if not eff_source or not eff_locator:
            raise VerificationError(
                f"Entry '{entry.id}': status '{new_status}' requires both "
                "'source_id' and 'source_locator'."
            )
        if not reviewer or not reviewer.strip():
            raise VerificationError(
                f"Entry '{entry.id}': status '{new_status}' requires a 'reviewer'."
            )

    if source_id is not None:
        entry.source_id = source_id
    if source_locator is not None:
        entry.source_locator = source_locator
    if reviewer is not None:
        entry.verified_by = reviewer.strip()
    entry.verification_status = new_status
    entry.validate()
    return entry
