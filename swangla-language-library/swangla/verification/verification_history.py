"""Append-only immutable verification history log."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any


class ImmutableHistoryError(RuntimeError):
    """Raised if code attempts to alter or erase verification audit history."""


@dataclass(frozen=True)
class VerificationEvent:
    """Single immutable verification audit entry."""

    event_id: int
    item_id: str
    action: str
    actor_id: str
    status_before: str | None
    status_after: str
    comment: str | None
    timestamp: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class VerificationHistory:
    """Append-only in-memory history log (mirrored to SQLite in ReviewQueue)."""

    def __init__(self) -> None:
        self._events: list[VerificationEvent] = []

    def append(
        self,
        *,
        item_id: str,
        action: str,
        actor_id: str,
        status_before: str | None,
        status_after: str,
        comment: str | None = None,
    ) -> VerificationEvent:
        ev = VerificationEvent(
            event_id=len(self._events) + 1,
            item_id=item_id,
            action=action,
            actor_id=actor_id,
            status_before=status_before,
            status_after=status_after,
            comment=comment,
            timestamp=datetime.now(timezone.utc).isoformat(),
        )
        self._events.append(ev)
        return ev

    def for_item(self, item_id: str) -> list[VerificationEvent]:
        return [e for e in self._events if e.item_id == item_id]

    def all(self) -> tuple[VerificationEvent, ...]:
        return tuple(self._events)

    def clear(self) -> None:
        raise ImmutableHistoryError("Verification history is immutable and cannot be cleared.")

    def delete(self, event_id: int) -> None:
        raise ImmutableHistoryError(
            f"Verification history event #{event_id} is immutable and cannot be deleted."
        )
