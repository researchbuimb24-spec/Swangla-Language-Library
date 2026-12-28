"""Advanced linguistic research modules for Pattani / Manchad."""

from .dialect_comparison import DialectComparator, normalized_similarity
from .linguistic_reports import ResearchSuite
from .morphology_rules import MorphologicalRuleRegistry, MorphologyRule
from .phonological_analysis import PhonologicalPatternAnalyzer
from .quality_report import generate_quality_report
from .village_research import VillageDialectResearch

__all__ = [
    "DialectComparator",
    "MorphologicalRuleRegistry",
    "MorphologyRule",
    "PhonologicalPatternAnalyzer",
    "ResearchSuite",
    "VillageDialectResearch",
    "generate_quality_report",
    "normalized_similarity",
]
