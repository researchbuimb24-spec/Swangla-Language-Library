# Fieldwork Data Collection Guide (`swangla.fieldwork`)

## Overview
`swangla.fieldwork` supports structured, ethical, consent-first community data collection stored separately from the historical dataset (`data/fieldwork.db`), ensuring zero accidental modification of the 147 historical LSI (1909) entries or `data/swangla.db`.

## Components
- **`SpeakerRegistry` / `SpeakerProfile`**: Mandatory `consent_granted=True`, optional `public_attribution_allowed`, automatic `"Anonymous speaker"` redaction.
- **`VillageRegistry` / `VillageRecord`**: Tracks villages explicitly registered by researchers (none fabricated/preloaded).
- **`VocabularyCollector` / `VocabSubmission`**: Captures original spelling, Roman transliteration, Devanagari, English, Hindi, POS, example sentence/translation, village, variety, speaker pronunciation, source note, collection date, and license. **Missing values stay `None`.**
- **`SentenceCollector` / `SentenceSubmission`**: Same strict missing-field and consent guarantees for sentences.
- **`FieldworkSessionManager`**: SQLite-backed session and submission storage.
- **`collection_export`**: Privacy-redacted JSON/CSV exports (`export_verified_vocabulary()` exports only `community_verified` rows).

## CLI Examples
```powershell
python -m swangla.cli fieldwork-add-word "EXAMPLE" --variety swangla_specific --village Pattan --consent
python -m swangla.cli fieldwork-add-sentence "EXAMPLE" --variety swangla_specific --consent
python -m swangla.cli export-verified verified_vocab.csv --format csv
```
*(Do not commit fabricated test submissions to repository data files; use `--fieldwork-db` / `--review-db` for sandbox testing.)*
