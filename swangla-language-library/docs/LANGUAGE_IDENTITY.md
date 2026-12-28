# Linguistic Identity of Swangla (Pattan Valley, Lahaul & Spiti)

## 1. Confirmed Facts

1. **Community vs. language distinction**:
   - **Swangla** is the name of a Scheduled Tribe community in Himachal Pradesh, India, residing primarily in the **Pattan Valley** along the Chandra-Bhaga (Chenab) river in Lahaul and Spiti district.
   - In primary international language catalogs, **"Swangla" is NOT listed as a separate language or dialect node**. Instead, it is listed as an **alternative name** (via ELCat and MultiTree) under **Pattani** (Glottocode: `patt1248`, ISO 639-3: `lae`).

2. **Genealogical classification (Glottolog 5.4, CC BY 4.0)**:
   - Family: `Sino-Tibetan` (`sino1245`)
   - Subfamily: `Bodic` (`bodi1256`)
   - Group: `West Himalayish` (`tibe1275`)
   - Branch: `Western West Himalayish` (`west2868`)
   - Subgroup: `Lahaulic` (`laha1249`)
   - Language: `Pattani` (`patt1248`, ISO 639-3: `lae`)
   - Recognized dialects in Glottolog 5.4:
     - `Central Pattani` (`cent2002`)
     - `Chamba-Lahuli` (`cham1308`)
     - `Eastern Pattani` (`east2348`)

3. **Endangerment status (Glottolog 5.4 / ELCat 2022)**:
   - Glottolog AES status: `threatened`
   - ELCat (Campbell et al. 2022): `Vulnerable` (40% certainty; "Pattani is used in the home, village, and for religion. Hindi is used in education and trade.")

4. **Relationships with neighbouring languages (NOT interchangeable)**:

| Label | Glottocode / ISO | Glottolog 5.4 Branch | Relationship to Pattani (`patt1248`) |
| --- | --- | --- | --- |
| **Pattani / Manchad / Manchāti / Paṭnī** | `patt1248` / `lae` | Western West Himalayish → Lahaulic | Primary language entry; `Swangla` appears as an alternative name |
| **Chamba-Lahuli** | `cham1308` / (under `lae`) | Western West Himalayish → Lahaulic → Pattani | Recognized dialect of Pattani; Grierson/Konow (1909, p. 461) describe it as "almost identical with Manchātī" |
| **Tinani (Ranglōī / Gondla)** | `tina1246` / `lbf` | Western West Himalayish → Lahaulic | **Separate sister language** in Lahaulic; do NOT mix vocabulary |
| **Bunan (Gahri)** | `gahr1239` / `bfu` | **Eastern** West Himalayish → Central-Eastern WH | **Separate sub-branch** of West Himalayish; do NOT mix vocabulary |
| **Bodh / Bhoti (Stod / Spiti)** | Tibetic languages (e.g., `spit1241`, etc.) | Bodish → Tibetic | **Different branch** (Tibetic, not West Himalayish); *Bodh* is primarily an ethno-religious (Buddhist) community term in Lahaul |
| **Hindi / Western Pahari (Kullui, etc.)** | Indo-Aryan | Indo-European | Unrelated family; heavy contact/loanword source, do NOT mix as native lexicon |

5. **Historical survey usage (LSI 1909, Public Domain)**:
   - *Linguistic Survey of India*, Vol. III, Part I (1909, pp. 453–468) documents **Manchātī or Paṭnī** (estimated 2,995 speakers; 1901 Census: 2,441) and **Chamba Lāhulī** (1901 Census: 1,543).
   - A full-text search of digitized LSI Vol. III, Part I (1909) and Vol. I, Part II (1928) returned **0 occurrences** of `Swang` / `Swangla`.

## 2. Disputed and Uncertain Points

1. **Is "Swangla" a distinct sub-dialect or an ethnonym?**
   - Primary catalogs (Glottolog 5.4, WALS, Grambank, PHOIBLE) and early surveys (LSI 1909) do **not** define a separate "Swangla dialect" distinct from general Pattani/Manchad.
   - Some academic and ethnographic descriptions note that members of the Swangla community speak Pattani/Manchad in the Pattan Valley, while some sources note linguistic overlap with Tinani near Sissu/Gondla or multilingualism in Hindi/Bhoti/Pahari.
   - Because no primary comparative wordlist inspected for this release explicitly labels individual lexical items as *"Swangla-specific"*, entries imported from LSI (1909) are explicitly tagged **`general_manchati_pattani`** or **`chamba_lahuli`**, **never** falsely labeled `swangla_specific`.

2. **Secondary alternative names requiring primary verification**:
   - Web summaries frequently cite names such as *Hendubhashe*, *Mellog kad*, *Songloboli*, and *Changsapa Boli*.
   - Of these, **`Changsapa Boli`** is attested in Glottolog 5.4 (via ELCat/MultiTree). *Hendubhashe*, *Mellog kad*, and *Songloboli* were **not** attested in Glottolog 5.4, LSI (1909), WALS, Grambank, or PHOIBLE and remain unverified pending direct inspection of printed primary sources (e.g., D. D. Sharma 1982/1989, S. R. Sharma 2006).

3. **Grammatical discrepancies across primary sources**:
   - **Inclusive vs. exclusive 1st-person pronouns**: LSI (1909, p. 455) lists dual/plural exclusive vs. inclusive forms (`ngye-ku` vs `ngyeny-yu`; `ngya-re` vs `ngye-na-re`), whereas Grambank `GB028` (coded from D. D. Sharma 1982) records `0` (absent).
   - **2nd-person politeness distinction**: LSI (1909, p. 455) lists ordinary `ka` vs. respectful `kye-na`, whereas Grambank `GB415` records `0` (absent).
   - Both differences could reflect dialect variation, historical change between ca. 1900 and 1982, or analytical differences; they are preserved transparently rather than reconciled by guessing.

## 3. Naming Decision for This Library

- The repository is named **`swangla-language-library`** and the Python package is **`swangla`** to reflect the user's community-centered documentation goal for the Swangla community of the Pattan Valley.
- It explicitly identifies its target language as **Pattani / Manchad (`patt1248`, ISO 639-3: `lae`)** and does **not** invent a separate language identity for "Swangla".
- Every lexical record carries a mandatory `variety_scope` field distinguishing `swangla_specific` from `general_manchati_pattani`, `central_pattani`, `eastern_pattani`, `chamba_lahuli`, and `unknown`.
