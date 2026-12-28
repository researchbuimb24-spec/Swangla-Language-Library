"""Village registry for Pattan Valley and neighbouring dialect documentation."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from ..dictionary.models import VALID_VARIETY_SCOPES
from .speaker_registry import FieldworkError


@dataclass
class VillageRecord:
    """Represents a village where language data is collected (never fabricated)."""

    village_id: str
    name: str
    valley: str | None = None
    variety_scope: str = "unknown"
    district: str | None = "Lahaul and Spiti"
    state: str | None = "Himachal Pradesh"
    notes: str = ""

    def validate(self) -> None:
        if not self.village_id.strip() or not self.name.strip():
            raise FieldworkError("village_id and name must be non-empty.")
        if self.variety_scope not in VALID_VARIETY_SCOPES:
            raise FieldworkError(f"Invalid variety_scope '{self.variety_scope}'.")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class VillageRegistry:
    """Tracks researcher-registered villages without preloading unverified claims."""

    def __init__(self) -> None:
        self._villages: dict[str, VillageRecord] = {}

    def register(self, village: VillageRecord) -> VillageRecord:
        village.validate()
        if village.village_id in self._villages:
            raise FieldworkError(f"Duplicate village_id '{village.village_id}'.")
        self._villages[village.village_id] = village
        return village

    def get(self, village_id: str) -> VillageRecord | None:
        return self._villages.get(village_id)

    def by_variety(self, variety_scope: str) -> list[VillageRecord]:
        return [v for v in self._villages.values() if v.variety_scope == variety_scope]

    def list_all(self) -> list[dict[str, Any]]:
        return [v.to_dict() for v in self._villages.values()]
