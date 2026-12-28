"""Documented morphological notes from public-domain LSI (1909) and open typology.

No paradigms are generated or extrapolated beyond what the cited sources state.
"""

from __future__ import annotations

from typing import Any

# Recorded verbatim from Linguistic Survey of India, Vol. III, Part I (1909),
# pp. 454-456 (Manchātī) and pp. 461-462 (Chamba Lāhulī).
LSI_1909_NOMINAL_SUFFIXES: dict[str, dict[str, Any]] = {
    "general_manchati_pattani": {
        "source_id": "lsi-1909-v3p1",
        "source_locator": "Vol. III, Part I, pp. 454-455",
        "plural_suffixes": {
            "after_vowels": "-re",
            "after_ng": "-dze",
            "after_n": "-de",
        },
        "case_suffixes": {
            "agent_instrumental_ablative": ["-dzi", "-tsi", "-zi", "-i"],
            "dative_singular": ["-bi"],
            "dative_plural": ["-ting"],
            "genitive_singular": ["-u", "-o"],
            "genitive_plural": ["-tu"],
            "terminative_locative_singular": ["-r", "-rang", "-ring", "-ri"],
            "terminative_locative_plural": ["-tang", "-ting"],
        },
    },
    "chamba_lahuli": {
        "source_id": "lsi-1909-v3p1",
        "source_locator": "Vol. III, Part I, pp. 461-462",
        "plural_suffixes": {"general": "-r"},
        "case_suffixes": {
            "agent_singular": ["-ts", "-e (after vowels)"],
            "agent_plural": ["-z"],
            "dative_singular": ["-bi", "-phi"],
            "dative_plural": ["-di"],
            "genitive_singular": ["-u", "-b"],
            "genitive_plural": ["-du"],
            "ablative": ["-doty"],
            "terminative_locative": ["-ri", "-ari", "-r"],
        },
    },
}

# Known analytical/diachronic discrepancies across cited primary sources.
SOURCE_DISCREPANCIES: list[dict[str, str]] = [
    {
        "feature": "1st-person inclusive/exclusive distinction",
        "lsi_1909": "Reports dual/plural inclusive vs. exclusive forms (Vol. III, Part I, p. 455).",
        "grambank_gb028": "Coded '0' (absent), citing D. D. Sharma (1982).",
        "status": "Unresolved; may reflect dialect variation, historical change, or analysis.",
    },
    {
        "feature": "2nd-person politeness distinction",
        "lsi_1909": "Reports ordinary vs. respectful 2SG pronouns (Vol. III, Part I, p. 455).",
        "grambank_gb415": "Coded '0' (absent), citing D. D. Sharma (1982).",
        "status": "Unresolved; preserved transparently without guessing.",
    },
]
