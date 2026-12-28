# Village & Dialect Research Guide (`VillageDialectResearch`)

Implemented in `swangla/research/village_research.py`.

## Principles
- **Strict separation:** `general_manchati_pattani`, `chamba_lahuli`, `tinani_excluded`, `bunan_excluded`, Bodh/Bhoti, and Hindi remain strictly separated.
- **No spelling-only inference:** Differences between historical (1909) and contemporary forms are surfaced side-by-side with explicit warnings — never labeled dialect divergence from spelling similarity alone.
- **Features:**
  - `village_stats()` / `filter_by_village(village)`
  - `dialect_stats()`
  - `historical_vs_contemporary(english_gloss)`
  - `alternative_spellings_by_gloss()`
