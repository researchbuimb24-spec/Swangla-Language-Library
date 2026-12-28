"""Example: normalizing, tokenizing, and analyzing real LSI (1909) text."""

from swangla import Sentences
from swangla.nlp import MorphologicalAnalyzer, Normalizer, Tokenizer, WordFrequencyAnalyzer

norm = Normalizer()
tok = Tokenizer()
ma = MorphologicalAnalyzer()
wf = WordFrequencyAnalyzer()

texts = [s["native_text"] for s in Sentences().filter(variety_scope="general_manchati_pattani")]
print("Normalized sample:", norm.normalize(texts[0]))
print("Tokens:", tok.tokenize(norm.normalize(texts[0])))
print("Morphology candidate:", ma.analyze("ghar-rang").to_dict()["suffixes"])
print("Frequency summary:", wf.summary(texts))
