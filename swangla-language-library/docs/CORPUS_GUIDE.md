# Structured Corpus Guide (`swangla.corpus`)

Nine standardized JSON datasets live under `data/corpus/`:

| Dataset | Current Count | Dialects Present | Notes |
| --- | --- | --- | --- |
| `historical_sentences.json` | `26` | `general_manchati_pattani` (22), `chamba_lahuli` (4) | Scan-verified LSI (1909) pp. 564–565 |
| `questions.json` | `8` | `general_manchati_pattani` (6), `chamba_lahuli` (2) | Scan-verified LSI (1909) pp. 564–565 |
| `modern_sentences.json` | `0` | — | Schema-ready |
| `conversations.json` | `0` | — | Schema-ready |
| `proverbs.json` | `0` | — | Schema-ready |
| `songs.json` | `0` | — | Schema-ready |
| `folktales.json` | `0` | — | Schema-ready |
| `literature.json` | `0` | — | Schema-ready |
| `educational_texts.json` | `0` | — | Schema-ready |

## Required Record Fields
`id`, `original_text`, `transliteration`, `translation`, `source_id`, `source_locator`, `dialect`, `collection_date`, `contributor_attribution`, `license`, `verification_status`, `category`, `notes`.

## Dialect Separation Rule
Allowed dialect codes enforce explicit isolation of neighbouring varieties:
- Pattani/Manchad: `general_manchati_pattani`, `central_pattani`, `eastern_pattani`, `swangla_specific`
- Distinct sibling/neighbour varieties (excluded when `exclude_neighbours=True`): `chamba_lahuli`, `tinani_excluded`, `bunan_excluded`.
