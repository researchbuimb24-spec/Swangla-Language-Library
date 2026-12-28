# Swangla Language Python Library (v0.7.0)

Installable, research-grade computational linguistics and community pilot platform for the **Swangla-associated variety of Pattani / Manchad** (`Glottocode: patt1248`, `ISO 639-3: lae`), Pattan Valley, Lahaul and Spiti, Himachal Pradesh, India.

> **Authenticity & pilot notice:** All **147** historical dictionary entries and **34** historical corpus records come verbatim from visually verified **public-domain LSI (1909)** scans. Zero fabricated vocabulary, accounts, audio recordings, or translations. Do **not** expose the stdlib HTTP server directly to the public internet; run locally or behind a TLS reverse proxy.

## Installation
```powershell
# Editable development install (repo checkout)
pip install -e ".[dev]"

# Normal wheel / sdist install (bundles data/ & sources.json via data-files)
pip install dist/swangla_language_library-0.7.0-py3-none-any.whl
```
Requires Python 3.10+. Runtime dependencies: **zero** (Python stdlib only).

## Onboarding & Pilot Portal
```powershell
# 1. Create initial administrator (no default accounts exist)
$env:SWANGLA_ADMIN_PASSWORD = "<strong-password>"
python -m swangla.cli init-admin --username lead_admin --user-id admin-001
Remove-Item Env:SWANGLA_ADMIN_PASSWORD

# 2. Launch local Community Pilot Portal
python -m swangla.cli serve --host 127.0.0.1 --port 8000
```

## Documentation
- [docs/V07_ONBOARDING_GUIDE.md](docs/V07_ONBOARDING_GUIDE.md)
- [docs/V07_RESEARCH_PROTOCOL.md](docs/V07_RESEARCH_PROTOCOL.md)
- [docs/V07_PILOT_AND_SECURITY.md](docs/V07_PILOT_AND_SECURITY.md)
- [docs/V06_API_REFERENCE.md](docs/V06_API_REFERENCE.md)
- [docs/V06_DEVELOPER_GUIDE.md](docs/V06_DEVELOPER_GUIDE.md)
- [docs/LANGUAGE_IDENTITY.md](docs/LANGUAGE_IDENTITY.md)
- [docs/COPYRIGHT_AND_LICENSING.md](docs/COPYRIGHT_AND_LICENSING.md)

## Blank Research Templates (`templates/`)
`vocabulary_template.csv`, `vocabulary_template.json`, `sentence_template.csv`, `audio_metadata_template.csv`, `cultural_archive_template.json`, `consent_record_template.json`.

## Dataset Statistics
- Historical dictionary (`data/dictionary.json` & `data/swangla.db`): **`147`** (`general_manchati_pattani: 88`, `chamba_lahuli: 59`, `sourced_unverified: 147`)
- Historical corpus (`data/corpus/`): **`34`** (`historical_sentences: 26`, `questions: 8`)
- Community-verified entries: **`0`**
- Cultural archive (`data/archive/`): **`0`** (`8` manifests)
- PHOIBLE 2.0 phonemes: **`44`** (`6` vowels, `38` consonants)

## Licensing
- **Code:** MIT ([LICENSE](LICENSE)). **Data:** Per-source licensing in [sources.json](sources.json).
