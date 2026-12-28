# Architecture Audit — Swangla Language Library (v0.5.0 → v0.6.0)

## 1. Existing Packages Inspected
- `swangla/dictionary/`: JSON store (`data/dictionary.json`, 147 entries) + SQLite/FTS5 (`data/swangla.db`, 147 rows) + CSV/JSON/SQLite acquisition pipeline + 34 semantic categories + verification guards + audit.
- `swangla/alphabet/`, `swangla/phonology/`, `swangla/grammar/`, `swangla/morphology/`, `swangla/culture/`: Read-only linguistic/reference modules grounded in Glottolog 5.4, PHOIBLE 2.0 `p1778b`, WALS (`ptt`), Grambank (`patt1248`), and LSI (1909).
- `swangla/learning/` & `swangla/sentences/`: 4-level `Learner`, 4-module `LearningCurriculum`, and LSI sentence/question/phrase corpora.
- `swangla/corpus/`: `CorpusManager` over 9 JSON datasets (`34` historical records).
- `swangla/nlp/`: 8 deterministic, configurable NLP classes.
- `swangla/research/`: `DialectComparator`, `PhonologicalPatternAnalyzer`, `MorphologicalRuleRegistry`, `ResearchSuite`, `VillageDialectResearch`, `generate_quality_report`.
- `swangla/speech/`: WAV/FLAC `AudioManager`, `PhonemeAnnotator`, `PronunciationReference`, `RecordingManager`, `TranscriptionStore`, `SpeechDataset`, `AudioLinkManager`.
- `swangla/translation/` & `swangla/archive/`: `BilingualDictionary`, `TranslationMemory`, `Aligner`, `TranslationEvaluator`, `TerminologyManager`, `CulturalArchive` (8 empty manifests).
- `swangla/community/`, `swangla/fieldwork/`, `swangla/verification/`: Separate SQLite workflows (`community_submissions.db`, `fieldwork.db`, `verification_queue.db`).
- `swangla/cli.py`: Unified CLI preserving all v0.1.0–v0.5.0 commands.

## 2. Disconnected Modules & Integration Gaps Identified
1. **No persistent authentication / RBAC:** In v0.5.0, `fieldwork-review --role` constructed an ephemeral `ReviewerRegistry` from a CLI argument rather than verifying an authenticated persistent account. **Fix in v0.6.0:** `swangla/auth/` with scrypt password hashing, persistent SQLite users, hashed expiring sessions, RBAC, and audit logging.
2. **No controlled promotion bridge:** `fieldwork.db` and `verification_queue.db` were isolated from `data/swangla.db` and `data/corpus/modern_sentences.json` with no transactional promotion, conflict detection, or rollback layer. **Fix in v0.6.0:** `swangla/integration/`.
3. **Duplicated submission concepts:** `swangla/community/workflow.py` and `swangla/fieldwork/` both store consent-guarded submissions; preserved as-is for backward compatibility, with `swangla/integration/` providing a unified promotion contract.
4. **No HTTP API or web UI:** Only Python APIs and CLI existed. **Fix in v0.6.0:** Convert `swangla/api.py` into package `swangla/api/` (preserving `from swangla.api import Dictionary`!) containing REST API (`PortalApp`), responsive HTML5 portal (`portal.py`), and stdlib `ThreadingHTTPServer` runner (`server.py`).
5. **No SQLite schema versioning/migrations/backup utility:** Databases lacked `schema_version`, explicit forward/rollback migrations, and online `.backup()`/`restore()`. **Fix in v0.6.0:** `swangla/db_maintenance.py`.

## 3. Baseline Integrity Check (Pre-v0.6.0)
- `data/dictionary.json` SHA-256: `d943eb5f405b65a28dee985f6e2ecb47095416be8406ebc69de4caf8b927239a` (`147` entries)
- `data/corpus/historical_sentences.json` SHA-256: `c80eb9d170fe778c2a4af9b619272170973fc68c937f2cab2150c8eec884eb44` (`26` entries)
- `data/swangla.db`: `PRAGMA integrity_check = ok`, `147` rows, tables `entries`, `entries_fts*`, `meta`.

## 4. Environment Constraints
- Third-party packages `argon2-cffi`, `bcrypt`, `fastapi`, `flask`, `uvicorn`, `httpx` are **not** installed in this environment.
- Password hashing uses Python stdlib **`hashlib.scrypt`** (memory-hard salted KDF) + `hmac.compare_digest` + `secrets.token_bytes`.
- HTTP API/portal uses Python stdlib **`http.server.ThreadingHTTPServer`** + testable in-process `PortalApp.handle_request()`.
- Build tools (`build`, `setuptools`, `wheel`, `pytest`) are installed and verified.
