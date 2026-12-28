# Vocabulary Expansion & Acquisition Pipeline

## Target & Current State
- **Long-term target:** `400,000` entries across `34` semantic categories (`swangla/dictionary/categories.py`).
- **Current verified/sourced count:** `147` entries (`0` fabricated filler entries).
  - Historical (`lsi-1909-v3p1`): `147` (`88` `general_manchati_pattani` + `59` `chamba_lahuli`)
  - Modern sourced: `0`
  - Community-verified: `0`
  - AI-suggested (isolated in `data/ai_suggestions.json`): `0`

## Supported Import Channels
1. **JSON / CSV → JSON store** (`swangla.dictionary.import_entries`) with automatic timestamped backups in `data/backups/`.
2. **Streaming CSV / JSON → SQLite + FTS5** (`SQLiteDictionaryStore.bulk_import_file`) with transactional batching (`batch_size=5000`).
3. **SQLite → SQLite** (`swangla.dictionary.pipeline.import_from_sqlite`) validating source IDs, redistribution flags, and verification policies row-by-row.

## Guardrails Enforced
- All imported source entries enter as `sourced_unverified` (or `unverified`); auto-importing `documented`, `community_verified`, or `ai_suggested` is rejected.
- Unregistered or `redistributable: false` sources in `sources.json` are blocked.
- Duplicate headwords within the same `variety_scope` are skipped; cognates across distinct varieties (`general_manchati_pattani` vs. `chamba_lahuli`) remain separate.
