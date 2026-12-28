# Copyright, Licensing, and Attribution Policy

## 1. Core Principle

No copyrighted dictionary, grammar, thesis, journal article, or CIIL/SPPEL
resource is bulk-copied into this repository without explicit permission or a
verified open license.

## 2. Sources Imported (Verified Open / Public Domain)

| `source_id` | Source | License / Status | What Was Imported |
| --- | --- | --- | --- |
| `glottolog-5.4` | Hammarström et al. (2026), *Glottolog 5.4* (`patt1248`) | **CC BY 4.0** | Classification, Glottocodes, dialect nodes, alternative names, AES endangerment |
| `phoible-2.0-ra1778` | Moran & McCloy (eds.), *PHOIBLE 2.0*, inventory `p1778b` / `RA 1778` (Ramaswami, citing D. D. Sharma 1982) | **CC BY-SA 3.0 Unported** | 44-segment phoneme inventory (38 consonants, 6 vowels) |
| `wals-online-ptt` | Dryer & Haspelmath (eds.), *WALS Online*, language `ptt` | **CC BY 4.0** | 33 typological feature values |
| `grambank-patt1248` | The Grambank Consortium, *Grambank*, language `patt1248` | **CC BY 4.0** | 172 coded (of 195 total) structural feature values |
| `lsi-1909-v3p1` | Grierson, G. A. (ed.) & Konow, S. (1909), *Linguistic Survey of India*, Vol. III, Part I | **Public Domain** (published 1909, India) | Selected grammatical/morphological notes and **scan-verified** lexical entries from *Manchātī or Paṭnī* and *Chamba Lāhulī* |

> **ShareAlike note:** `data/phonology_phoible.json` is derived from PHOIBLE 2.0 and is distributed under **CC BY-SA 3.0 Unported**.

## 3. Sources Registered Only (NOT Imported)

The following important primary/secondary sources are registered in `sources.json`
with `"imported": false` because they are copyrighted, unavailable as open-access
full text, or lack explicit redistribution licensing:

- **Suhnu Ram Sharma (2006)**, "A Manchad grammar", *IIAS Newsletter* 42: 30 — original `iias.asia` PDF URL returned HTTP 404; Leiden handle `hdl:1887/12775` resolves to Leiden repository metadata (license not confirmed for redistribution).
- **Suhnu Ram Sharma (2000)**, "Manchad word order" — cited by WALS; full text not inspected or licensed for import.
- **D. D. Sharma (1982)**, *Studies in Tibeto-Himalayan Linguistics: A descriptive analysis of Paṭṭani (A dialect of Lahaul)* — copyrighted monograph (not bulk-copied). Only open CC-licensed derivative feature/segment metadata from WALS, Grambank, and PHOIBLE is referenced.
- **D. D. Sharma (1989)**, *Tribal Languages of Himachal Pradesh, Part 1* — copyrighted monograph (not imported).
- **A. H. Diack (1896)**, *The Kulu Dialect of Hindi... with a Patan vocabulary* — referenced by LSI 1909; not directly inspected in full here (note: 1896 publication is likely public domain in many jurisdictions, but uninspected so not imported).
- **T. Grahame Bailey (1905)**, *The Languages of Chamba State* — referenced by LSI 1909; not directly inspected in full here.
- **A. H. Francke (1909)**, "Tabellen der Pronomina und Verba in den drei Sprachen Lahoul's: Bunan, Manchad und Tinan", *ZDMG* 63: 65–97 — referenced by Glottolog; not directly inspected in full here.
- **George van Driem (2001)**, *Languages of the Himalayas* — copyrighted handbook (not imported).
- **Manuel Widmer (2014 / 2017)**, *A Grammar of Bunan* — Bunan (`gahr1239`) source only, cited strictly for subclassification contrast; **zero Bunan vocabulary imported**.
- **K. S. Singh (ed.)**, *People of India: Himachal Pradesh* — copyrighted ethnographic volume (not imported).
- **SPPEL (`sppel.org`)** — searched; no dedicated indexed profile for Pattani/Manchad/Swangla found under those names. Copyright/terms prohibit bulk redistribution without permission.
- **CIIL Bhasha Sanchika (`sanchika.ciil.org`)** — searched; no dedicated indexed entries for Pattani/Manchad/Swangla found under those names. Not imported.
- **STEDT (UC Berkeley)** — catalog/database reference noted; not bulk-imported without verifying specific lexical source licenses.

## 4. Handling AI-Suggested Entries

- `data/ai_suggestions.json` is isolated from `data/dictionary.json`.
- Verification status `ai_suggested` is never automatically promoted to
  `documented` or `community_verified`.
- In this research-based release, `data/ai_suggestions.json` contains **zero**
  invented words (`[]`) because no speculative vocabulary should be generated.
