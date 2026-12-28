"""Verified linguistic identity and community-context metadata (Glottolog 5.4)."""

from __future__ import annotations

from typing import Any

LANGUAGE_IDENTITY: dict[str, Any] = {
    "repository_label": "Swangla (Pattan Valley, Lahaul and Spiti, Himachal Pradesh, India)",
    "catalog_name": "Pattani",
    "glottocode": "patt1248",
    "iso639_3": "lae",
    "wals_code": "ptt",
    "classification_source": "glottolog-5.4",
    "classification_path": [
        {"name": "Sino-Tibetan", "glottocode": "sino1245"},
        {"name": "Bodic", "glottocode": "bodi1256"},
        {"name": "West Himalayish", "glottocode": "tibe1275"},
        {"name": "Western West Himalayish", "glottocode": "west2868"},
        {"name": "Lahaulic", "glottocode": "laha1249"},
        {"name": "Pattani", "glottocode": "patt1248"},
    ],
    "dialects_in_glottolog": [
        {"name": "Central Pattani", "glottocode": "cent2002"},
        {"name": "Chamba-Lahuli", "glottocode": "cham1308"},
        {"name": "Eastern Pattani", "glottocode": "east2348"},
    ],
    "coordinates_glottolog": {"latitude": 32.6963, "longitude": 76.5966},
    "endangerment": {
        "glottolog_aes": "threatened",
        "elcat_2022": "Vulnerable (40% certainty)",
    },
    "alternative_names_glottolog": [
        "Chamba",
        "Chamba Lahuli",
        "Chamba Lāhulī",
        "Changsapa Boli",
        "Lahul",
        "Lahuli",
        "Lahuli de Chamba",
        "Manchad",
        "Manchati",
        "Manchāti",
        "Mantśati",
        "Monchāti",
        "Patan",
        "Patni",
        "Pattani",
        "Swangla",
    ],
    "swangla_identity_note": (
        "Swangla is a Scheduled Tribe community of the Pattan Valley. "
        "Primary international catalogs (Glottolog 5.4, WALS, Grambank, PHOIBLE) "
        "do not recognize 'Swangla' as a separate language or dialect node; "
        "it appears as an alternative name under Pattani (patt1248 / lae)."
    ),
}

NEIGHBOURING_LANGUAGES_EXCLUDED: list[dict[str, str]] = [
    {
        "name": "Tinani (Ranglōī / Gondla)",
        "glottocode": "tina1246",
        "iso639_3": "lbf",
        "relationship": "Sister language in Lahaulic (laha1249); distinct from Pattani.",
    },
    {
        "name": "Bunan (Gahri)",
        "glottocode": "gahr1239",
        "iso639_3": "bfu",
        "relationship": "Eastern West Himalayish (separate branch); distinct from Pattani.",
    },
    {
        "name": "Bodh / Bhoti (Tibetic varieties)",
        "glottocode": "multiple Tibetic codes",
        "iso639_3": "various",
        "relationship": "Tibetic branch (Bodish), not West Himalayish; Bodh is also a community/religious term.",
    },
]
