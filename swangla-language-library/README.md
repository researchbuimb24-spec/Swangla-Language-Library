# Swangla Language Python Library

A research-based, developer-friendly Python computational linguistics library for the **Swangla-associated variety of Pattani / Manchad** (`Glottocode: patt1248`, `ISO 639-3: lae`), spoken in the **Pattan Valley, Lahaul and Spiti, Himachal Pradesh, India**.

> **Linguistic identity & honesty notice:** *Swangla* is a Scheduled Tribe community of the Pattan Valley. Primary catalogs (**Glottolog 5.4**, **WALS**, **Grambank**, **PHOIBLE**) list Swangla as an alternative name under **Pattani (`patt1248` / `lae`)**, not a separate language node. See [docs/LANGUAGE_IDENTITY.md](docs/LANGUAGE_IDENTITY.md).
>
> **Anti-fabrication policy:** All 147 existing lexical entries (`lae-lsi-m-*`, `lae-lsi-cl-*`) and 26 everyday sentences are preserved verbatim from visually inspected **public-domain LSI (1909)** scans. No filler words are invented toward the 400,000 long-term vocabulary target; undocumented greetings, numbers, conversations, and proverbs are honestly marked pending community input.

## Phase 2 Architecture

```text
swangla-language-library/
├── swangla/
│   ├── api.py           # High-level Dictionary facade
│   ├── alphabet/        # Alphabet & provisional Transliterator
│   ├── dictionary/      # Phase 1 JSON store + Phase 2 400K SQLite/FTS5, 34 categories, VocabRecord
│   ├── learning/        # 4-level beginner learning foundation (honest gaps marked)
│   ├── sentences/       # Sentences, Questions, Phrases, Conversations, Proverbs corpora
│   ├── grammar/         # 19-topic grammar guide + WALS/Grambank + source discrepancies
│   ├── phonology/       # PHOIBLE 2.0 (RA 1778, 44 segments)
│   ├── morphology/      # Documented LSI (1909) nominal suffixes
│   ├── culture/         # Verified Glottolog 5.4 identity & excluded neighbouring languages
│   ├── unicode_utils.py # NFC/NFD normalization & diacritic-insensitive folding
│   └── cli.py           # Unified `swangla` CLI
├── data/
│   ├── dictionary.json            # 147 untouched Phase 1 scan-verified entries
│   ├── swangla.db                 # Indexed SQLite + FTS5 database (400K-ready)
│   ├── ai_suggestions.json        # Isolated AI staging file (0 entries)
│   ├── alphabet.json              # 44 documented phonemes (PHOIBLE 2.0)
│   ├── orthography.json           # Oral/Roman/Devanagari/IPA writing-system status
│   ├── transliteration_table.json # Provisional Roman → IPA → Devanagari table
│   ├── pronunciation_guide.json   # Articulatory notes & unresolved tone/stress
│   ├── sentences.json             # 26 scan-verified LSI (1909) sentences
│   ├── questions.json             # 8 scan-verified interrogatives
│   ├── phrases.json               # 8 scan-verified phrases & imperatives
│   ├── conversations.json         # Empty schema ready for community fieldwork
│   ├── proverbs.json              # Empty schema ready for community fieldwork
│   ├── phonology_phoible.json     # 44 segments (CC BY-SA 3.0)
│   └── typology_patt1248.json     # 33 WALS + 172/195 coded Grambank (CC BY 4.0)
├── docs/
│   ├── LANGUAGE_IDENTITY.md
│   └── COPYRIGHT_AND_LICENSING.md
├── scripts/
├── tests/
├── sources.json
└── pyproject.toml
```

## Quick Start (Python API)

```python
from swangla import (
    Alphabet,
    Conversations,
    Dictionary,
    Grammar,
    Learner,
    Phrases,
    Proverbs,
    Questions,
    Sentences,
    Transliterator,
    format_swg_id,
)

# Dictionary (JSON + 400K-ready SQLite/FTS5)
d = Dictionary()
print(len(d))                            # 147 (zero fabricated entries)
print(d.search("water"))                 # Manchāṭī 'Ti' + Chamba Lāhuḷī 'Ti'
print(d.progress_report())               # Honest status breakdown vs 400,000 target
print(format_swg_id(1))                  # 'SWG-000001'

# Alphabet & provisional transliteration
alpha = Alphabet()
print(len(alpha.vowels()), len(alpha.consonants()))  # 6 vowels, 38 consonants
print(Transliterator().lsi_to_approximate_ipa("Ṭirā"))

# Learning foundation (Levels 1-4)
learner = Learner()
print(learner.level1_basic_words())
print(learner.level2_numbers())
print(learner.level3_family_and_people())

# Grammar (19 topics + historical vs. modern discrepancies)
g = Grammar()
print(g.get_topic("cases"))
print(g.discrepancies())

# Sentences & questions
print(Sentences().search("name"))
print(Questions().count())               # 8 scan-verified questions
```

## CLI Usage

```powershell
python -m swangla.cli info
python -m swangla.cli stats
python -m swangla.cli progress
python -m swangla.cli sync-db
python -m swangla.cli bulk-import candidates.csv --batch-size 5000 --dry-run
python -m swangla.cli alphabet
python -m swangla.cli grammar cases
python -m swangla.cli learn --level 2
python -m swangla.cli sentences
python -m swangla.cli questions
python -m swangla.cli phrases
python -m swangla.cli categories
python -m swangla.cli audit
```

## Licensing

- **Code:** MIT (see [LICENSE](LICENSE)).
- **Data:** Per-source licensing recorded in [sources.json](sources.json) and [docs/COPYRIGHT_AND_LICENSING.md](docs/COPYRIGHT_AND_LICENSING.md).
