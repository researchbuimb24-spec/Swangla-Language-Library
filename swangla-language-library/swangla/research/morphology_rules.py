"""Configurable morphological rule registry preserving dialect boundaries."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass
class MorphologyRule:
    """Single documented or candidate affix rule."""

    rule_id: str
    affix_type: str  # "prefix" | "suffix"
    form: str
    gloss: str
    variety_scope: str
    source_id: str
    source_locator: str
    status: str = "sourced_unverified"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class MorphologicalRuleRegistry:
    """Manages extensible morphological rules separated by variety."""

    def __init__(self) -> None:
        self._rules: dict[str, MorphologyRule] = {}
        self._seed_lsi_1909()

    def _seed_lsi_1909(self) -> None:
        seeds = [
            MorphologyRule("M-PRE-001", "prefix", "ma-", "declarative negative", "general_manchati_pattani", "lsi-1909-v3p1", "Vol. III, Part I, p. 458"),
            MorphologyRule("M-PRE-002", "prefix", "tha-", "prohibitive negative imperative", "general_manchati_pattani", "lsi-1909-v3p1", "Vol. III, Part I, p. 458"),
            MorphologyRule("M-SUF-001", "suffix", "-re", "plural after vowels", "general_manchati_pattani", "lsi-1909-v3p1", "Vol. III, Part I, p. 454"),
            MorphologyRule("M-SUF-002", "suffix", "-dzi", "agent/instrumental/ablative", "general_manchati_pattani", "lsi-1909-v3p1", "Vol. III, Part I, p. 454"),
            MorphologyRule("M-SUF-003", "suffix", "-tsi", "agent/instrumental/ablative", "general_manchati_pattani", "lsi-1909-v3p1", "Vol. III, Part I, p. 454"),
            MorphologyRule("M-SUF-004", "suffix", "-bi", "dative singular", "general_manchati_pattani", "lsi-1909-v3p1", "Vol. III, Part I, p. 454"),
            MorphologyRule("M-SUF-005", "suffix", "-rang", "locative/terminative singular", "general_manchati_pattani", "lsi-1909-v3p1", "Vol. III, Part I, p. 454"),
            MorphologyRule("M-SUF-006", "suffix", "-ring", "locative/terminative singular", "general_manchati_pattani", "lsi-1909-v3p1", "Vol. III, Part I, p. 454"),
            MorphologyRule("CL-SUF-001", "suffix", "-r", "plural marker", "chamba_lahuli", "lsi-1909-v3p1", "Vol. III, Part I, p. 461"),
            MorphologyRule("CL-SUF-002", "suffix", "-doty", "ablative marker", "chamba_lahuli", "lsi-1909-v3p1", "Vol. III, Part I, p. 461"),
            MorphologyRule("CL-SUF-003", "suffix", "-phi", "dative singular marker", "chamba_lahuli", "lsi-1909-v3p1", "Vol. III, Part I, p. 461"),
        ]
        for rule in seeds:
            self._rules[rule.rule_id] = rule

    def add(self, rule: MorphologyRule) -> None:
        if rule.affix_type not in {"prefix", "suffix"}:
            raise ValueError(f"Invalid affix_type: {rule.affix_type}")
        if rule.rule_id in self._rules:
            raise ValueError(f"Duplicate rule_id: {rule.rule_id}")
        self._rules[rule.rule_id] = rule

    def list(self, *, variety_scope: str | None = None, affix_type: str | None = None) -> list[MorphologyRule]:
        rules = list(self._rules.values())
        if variety_scope:
            rules = [r for r in rules if r.variety_scope == variety_scope]
        if affix_type:
            rules = [r for r in rules if r.affix_type == affix_type]
        return rules

    def export_json(self, output_path: Path | str) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(
            json.dumps([r.to_dict() for r in self._rules.values()], ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        return out
