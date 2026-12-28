# Swangla Language Library v0.4.0 — Research Platform Guide

## New Packages in v0.4.0
- **`swangla.research`** — `DialectComparator`, `PhonologicalPatternAnalyzer`, `MorphologicalRuleRegistry`, `ResearchSuite`.
- **`swangla.speech`** — `AudioManager` (WAV via stdlib `wave` + FLAC binary `STREAMINFO` parser), `PhonemeAnnotator` (checked vs. PHOIBLE RA 1778), `PronunciationReference`, `RecordingManager` (consent/privacy guard), `TranscriptionStore`, `SpeechDataset` (`ASR_MODEL_STATUS = "no_trained_model_available"`).
- **`swangla.translation`** — `BilingualDictionary` (`MT_MODEL_STATUS = "no_trained_model_available"`), `TranslationMemory`, `Aligner`, `TranslationEvaluator`, `TerminologyManager`.
- **`swangla.archive`** — `CulturalArchive` & `ArchiveDocument` over 8 copyright/consent-guarded manifests in `data/archive/`.

## Practical Researcher Examples

```python
from swangla import (
    BilingualDictionary,
    CulturalArchive,
    DialectComparator,
    PhonologicalPatternAnalyzer,
    ResearchSuite,
    TerminologyManager,
    TranslationMemory,
)

# 1. Compare Pattani/Manchad vs Chamba Lahuli without merging
cmp = DialectComparator().compare("general_manchati_pattani", "chamba_lahuli")
print(cmp["shared_gloss_count"], cmp["mean_normalized_similarity"])

# 2. Phonological & LSI orthographic report
print(PhonologicalPatternAnalyzer().report()["phoible_inventory"])

# 3. Validate sources & licensing
print(ResearchSuite().validate_sources()["ok"])

# 4. Bilingual lookup & missing Hindi detection
print(BilingualDictionary().lookup_english("Water"))
print(TerminologyManager().missing_translations())

# 5. Fuzzy translation memory over scan-verified LSI (1909) sentences
print(TranslationMemory().query("Kanu min chhi?"))

# 6. Cultural archive status
print(CulturalArchive().stats())
```

## Researcher CLI Commands

```powershell
python -m swangla.cli compare-dialects
python -m swangla.cli phonology-report
python -m swangla.cli validate-sources
python -m swangla.cli corpus-report
python -m swangla.cli archive-stats
python -m swangla.cli missing-translations
python -m swangla.cli research-search water
python -m swangla.cli export-dataset out.csv --format csv
```

## Scientific Honesty Disclaimers
- **ASR:** No trained speech recognition model exists yet (`swangla.speech.ASR_MODEL_STATUS == "no_trained_model_available"`).
- **MT:** No trained machine translation model exists yet (`swangla.translation.MT_MODEL_STATUS == "no_trained_model_available"`).
- **Hindi glosses:** Zero Hindi translations fabricated; `lookup_hindi()` honestly reports `missing_hindi_gloss_in_open_sources` until verified sources are added.
- **Copyright:** All 8 cultural archive manifests start empty (`0` documents); copyrighted books cannot be stored with `language_text`.
