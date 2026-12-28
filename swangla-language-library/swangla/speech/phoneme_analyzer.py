"""Phoneme-level time-aligned annotation checked against PHOIBLE RA 1778."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from ..phonology import get_consonants, get_vowels


@dataclass
class PhonemeAnnotation:
    """Time-aligned phoneme segment inside an audio recording."""

    audio_id: str
    start_sec: float
    end_sec: float
    ipa_segment: str
    in_phoible_ra1778: bool
    annotator_id: str
    notes: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class PhonemeAnnotator:
    """Validates and stores phoneme-level annotations against PHOIBLE 2.0 `p1778b`."""

    def __init__(self) -> None:
        self.known_segments: set[str] = set(get_consonants()) | set(get_vowels())
        self.annotations: list[PhonemeAnnotation] = []

    def add(
        self,
        *,
        audio_id: str,
        start_sec: float,
        end_sec: float,
        ipa_segment: str,
        annotator_id: str,
        notes: str = "",
    ) -> PhonemeAnnotation:
        if start_sec < 0 or end_sec <= start_sec:
            raise ValueError("Require 0 <= start_sec < end_sec.")
        seg = ipa_segment.strip("/[] ")
        ann = PhonemeAnnotation(
            audio_id=audio_id,
            start_sec=round(start_sec, 4),
            end_sec=round(end_sec, 4),
            ipa_segment=seg,
            in_phoible_ra1778=seg in self.known_segments,
            annotator_id=annotator_id,
            notes=notes,
        )
        self.annotations.append(ann)
        return ann

    def for_audio(self, audio_id: str) -> list[PhonemeAnnotation]:
        return [a for a in self.annotations if a.audio_id == audio_id]
