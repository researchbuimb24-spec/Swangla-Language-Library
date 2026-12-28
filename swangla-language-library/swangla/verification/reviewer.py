"""Authorized reviewer registry enforcing permissions for community verification."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


class AuthorizationError(PermissionError):
    """Raised when an unauthorized reviewer attempts a privileged verification action."""


@dataclass
class Reviewer:
    """Represents a reviewer and their verification permissions."""

    reviewer_id: str
    role: str  # e.g., "community_elder", "linguist", "contributor_reviewer"
    can_community_verify: bool = False
    can_mark_documented: bool = False
    can_reject: bool = True
    display_name: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class ReviewerRegistry:
    """Stores authorized reviewers for verification workflow enforcement."""

    def __init__(self) -> None:
        self._reviewers: dict[str, Reviewer] = {}

    def register(self, reviewer: Reviewer) -> Reviewer:
        if not reviewer.reviewer_id.strip():
            raise ValueError("reviewer_id must be non-empty.")
        if reviewer.reviewer_id in self._reviewers:
            raise ValueError(f"Duplicate reviewer_id '{reviewer.reviewer_id}'.")
        self._reviewers[reviewer.reviewer_id] = reviewer
        return reviewer

    def get(self, reviewer_id: str) -> Reviewer | None:
        return self._reviewers.get(reviewer_id)

    def require_permission(self, reviewer_id: str, target_status: str) -> Reviewer:
        reviewer = self.get(reviewer_id)
        if reviewer is None:
            raise AuthorizationError(f"Unknown reviewer '{reviewer_id}'.")
        if target_status == "community_verified" and not reviewer.can_community_verify:
            raise AuthorizationError(
                f"Reviewer '{reviewer_id}' lacks permission to mark 'community_verified'."
            )
        if target_status == "documented" and not reviewer.can_mark_documented:
            raise AuthorizationError(
                f"Reviewer '{reviewer_id}' lacks permission to mark 'documented'."
            )
        return reviewer
