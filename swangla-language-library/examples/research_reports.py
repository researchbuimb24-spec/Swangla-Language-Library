"""Example: running source validation, phonology, and sentence structure reports."""

from swangla import PhonologicalPatternAnalyzer, ResearchSuite

rs = ResearchSuite()
print("Sources valid:", rs.validate_sources()["ok"])
print("Sentence structure:", rs.sentence_structure_report()["mean_tokens"], "mean tokens")
print("PHOIBLE segments:", PhonologicalPatternAnalyzer().report()["phoible_inventory"]["total_segments"])
