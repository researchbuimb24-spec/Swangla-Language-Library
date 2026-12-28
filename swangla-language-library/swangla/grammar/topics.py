"""Expanded source-cited grammar reference covering all 19 core topics."""

from __future__ import annotations

from typing import Any

from ..morphology.paradigms import SOURCE_DISCREPANCIES
from .overview import get_grambank_features, get_wals_features, get_word_order_summary

GRAMMAR_TOPICS: dict[str, dict[str, Any]] = {
    "nouns": {
        "summary": "Marked for number and case suffixes; no noun-class/gender system reported in Grambank.",
        "examples": ["mi → mi-re ('men')", "rhang → rhang-dze ('horses')", "nabran → nabran-de ('mares')"],
        "sources": ["lsi-1909-v3p1 (p. 454)", "wals-online-ptt (33A, 34A, 51A)", "grambank-patt1248 (GB321=0)"],
        "confidence": "documented_historical_and_typological",
    },
    "pronouns": {
        "summary": "1st, 2nd, and 3rd person pronouns with singular/dual/plural paradigms in LSI (1909).",
        "examples": ["1SG ge", "1PL ngye-re (excl. ngya-re / incl. ngye-na-re in LSI p. 455)", "2SG kā / respectful kye-na", "3SG du", "3PL do-re"],
        "sources": ["lsi-1909-v3p1 (pp. 455, 532, 536)", "grambank-patt1248 (GB028=0, GB030=0, GB031=1, GB415=0)"],
        "confidence": "disputed_across_sources",
    },
    "verbs": {
        "summary": "Finite verbs attach pronominal suffixes (1SG -ga/-g, 2SG -na/-n, 3SG -d/∅, 1/2PL -ni/-n, 3PL -re/-r) and auxiliaries shu- / tot’.",
        "examples": ["teng-bo-g ('I strike')", "pi-pa-d ('he comes')", "lha-i-ga ('I have done')", "teng-ri-ga ('I have beaten')"],
        "sources": ["lsi-1909-v3p1 (pp. 456-457)", "grambank-patt1248 (GB300=1, GB403=1)"],
        "confidence": "documented_historical",
    },
    "adjectives": {
        "summary": "Adjectives precede the modified noun (Adj–Noun order); degree words precede adjectives.",
        "examples": ["tshangsi rhang-ngu ('of the white horse')", "i ma-shi yo ('a bad boy')"],
        "sources": ["lsi-1909-v3p1 (p. 455)", "wals-online-ptt (87A, 91A)"],
        "confidence": "high_cross_source_agreement",
    },
    "adverbs": {
        "summary": "Spatial/temporal adverbs documented in LSI Standard Words; dedicated derivational adverbial morphology requires modern grammar verification.",
        "examples": ["to-ring ('up')", "yong ('down')", "oi ('far')", "tsam-be ('near')", "en-teg ('now')"],
        "sources": ["lsi-1909-v3p1 (pp. 459, 544)"],
        "confidence": "partial_needs_modern_source",
    },
    "gender": {
        "summary": "Natural gender distinguished lexically or with qualifying words; no grammatical noun-gender system.",
        "examples": ["rhaz ('he-goat') / lā ('she-goat')", "rhang ('horse') / nabran ('mare')", "khui ('dog') / mingara-khui ('bitch')"],
        "sources": ["lsi-1909-v3p1 (p. 454)", "grambank-patt1248 (GB030=0, GB321=0)"],
        "confidence": "high_cross_source_agreement",
    },
    "number": {
        "summary": "Three-way singular / dual / plural attested in Grambank (GB031=1, GB042-044=1); LSI 1909 notes plural suffixes -re, -dze, -de (and -r in Chamba Lāhuḷī).",
        "examples": ["mi-re ('men')", "rhang-dze ('horses')", "nabran-de ('mares')"],
        "sources": ["lsi-1909-v3p1 (pp. 454, 461)", "wals-online-ptt (33A, 34A)", "grambank-patt1248 (GB031=1, GB042=1, GB043=1, GB044=1)"],
        "confidence": "high_cross_source_agreement",
    },
    "cases": {
        "summary": "Ergative flagging alignment (GB409=1) with case suffixes: agent/instrumental/ablative, dative, genitive, terminative/locative.",
        "examples": ["ba-zi ('by the father')", "ba-bi ('to the father')", "mi-u ('of a man')", "ghar-rang ('in the house')", "khuang-dzi ('from the well')"],
        "sources": ["lsi-1909-v3p1 (pp. 454-455)", "wals-online-ptt (51A)", "grambank-patt1248 (GB408=0, GB409=1, GB410=0)"],
        "confidence": "high_cross_source_agreement",
    },
    "tense": {
        "summary": "Present, past, and future constructions attested in LSI 1909; no multiple remoteness past/future distinctions (GB309=0).",
        "examples": ["Present: teng-bo-g ('I strike')", "Past: lha-i-ga ('I have done')", "Future: yo-g ('I shall go')"],
        "sources": ["lsi-1909-v3p1 (pp. 456-457)", "grambank-patt1248 (GB309=0, GB521=0)"],
        "confidence": "documented_historical",
    },
    "aspect": {
        "summary": "Progressive/periphrastic forms built from verbal nouns + copula (LSI 1909); no non-inflecting aspect auxiliary particle (GB520=0).",
        "examples": ["roag-tsa to-re ('they are grazing')", "teng-dza to-ni ('we are striking')"],
        "sources": ["lsi-1909-v3p1 (pp. 456-457)", "grambank-patt1248 (GB520=0)"],
        "confidence": "documented_needs_modern_detail",
    },
    "mood": {
        "summary": "Overt verbal mood marking attested (GB312=1); no non-inflecting mood particle (GB519=0). Imperatives use bare stem, -u, -tu, or plural -ni.",
        "examples": ["il-a ('go')", "rā-u ('give')", "lep-tu ('take')"],
        "sources": ["lsi-1909-v3p1 (p. 457)", "grambank-patt1248 (GB312=1, GB519=0)"],
        "confidence": "high_cross_source_agreement",
    },
    "negation": {
        "summary": "Preverbal negative prefix ma- for declarative negation; prohibitive prefix tha- for negative imperatives (LSI 1909).",
        "examples": ["ma ra-i-na ('gavest not')", "ma shut’ ('no / is not')", "tha lha-n ('make not')"],
        "sources": ["lsi-1909-v3p1 (p. 458)", "wals-online-ptt (112A, 143A, 143E, 144R)"],
        "confidence": "high_cross_source_agreement",
    },
    "question_formation": {
        "summary": "No polar question particle (WALS 92A; GB262/264=0); WALS 116A codes interrogative verb morphology. Content interrogatives occur in situ (GB326=1).",
        "examples": ["Kanu min chhi? ('What is your name?')", "Di rhang taipa shut’? ('How old is this horse?')"],
        "sources": ["lsi-1909-v3p1 (p. 564)", "wals-online-ptt (92A, 116A)", "grambank-patt1248 (GB257=0, GB262=0, GB326=1)"],
        "confidence": "high_cross_source_agreement",
    },
    "word_order": {
        "summary": "Canonical SOV (SV, OV) word order with postpositions, Gen–N, Adj–N, Dem–N, Num–N, and Deg–Adj.",
        "examples": ["Di ṭangga do-bi rāu ('This rupee him-to give')"],
        "sources": ["lsi-1909-v3p1 (p. 458)", "wals-online-ptt (81A-91A)"],
        "confidence": "high_cross_source_agreement",
    },
    "sentence_structure": {
        "summary": "No dedicated passive voice (LSI p. 458). Relative clauses are reported as NRel in WALS 90A/90C (Sharma 2000), showing contact influence noted also by LSI p. 456.",
        "examples": ["Gye teng-sa yo-g ('I shall be struck', lit. 'I striking shall-go')"],
        "sources": ["lsi-1909-v3p1 (pp. 456, 458)", "wals-online-ptt (90A, 90C, 96A)"],
        "confidence": "documented_cross_source",
    },
    "postpositions": {
        "summary": "Postpositional NP structure (WALS 85A); spatial/relational postpositions follow case-marked or bare nouns.",
        "examples": ["poyang ('under')", "kachang ('near')", "thal-e ('behind')", "tui ('before')", "bichang ('among')"],
        "sources": ["lsi-1909-v3p1 (p. 455)", "wals-online-ptt (85A, 95A)"],
        "confidence": "high_cross_source_agreement",
    },
    "agreement": {
        "summary": "Pronominal agreement suffixes on finite verbs mark subject person/number (LSI p. 456); person neutralizations occur in some TAM contexts (GB400=1).",
        "examples": ["1SG -ga/-g", "2SG -na/-n", "3SG -d/∅", "1/2PL -ni/-n", "3PL -re/-r"],
        "sources": ["lsi-1909-v3p1 (p. 456)", "grambank-patt1248 (GB400=1)"],
        "confidence": "documented_historical_and_typological",
    },
    "possession": {
        "summary": "Adnominal possession marked by suffix on possessor (GB432=1; LSI genitive -u/-o SG, -tu PL). Predicative possession uses locative/existential construction (GB252=1).",
        "examples": ["mi-u ('of a man')", "rhang-ngu ('of a horse')", "bā-tu ('of fathers')"],
        "sources": ["lsi-1909-v3p1 (p. 454)", "wals-online-ptt (86A)", "grambank-patt1248 (GB250=0, GB252=1, GB432=1)"],
        "confidence": "high_cross_source_agreement",
    },
    "imperatives": {
        "summary": "Formed with bare verb stem, -u, -tu (singular), or -ni (plural). Prohibitives use prefix tha-.",
        "examples": ["il-a ('go')", "jo ('walk')", "rā-u ('give')", "lep-tu ('take')", "tha lha-n ('do not make')"],
        "sources": ["lsi-1909-v3p1 (pp. 457-458)"],
        "confidence": "documented_historical",
    },
}


class Grammar:
    """Developer-friendly interface to Pattani / Manchad grammar documentation."""

    def topics(self) -> list[str]:
        return list(GRAMMAR_TOPICS.keys())

    def get_topic(self, topic: str) -> dict[str, Any] | None:
        return GRAMMAR_TOPICS.get(topic.casefold())

    def word_order(self) -> dict[str, str]:
        return get_word_order_summary()

    def wals_features(self) -> list[dict[str, Any]]:
        return get_wals_features()

    def grambank_features(self, *, coded_only: bool = True) -> list[dict[str, Any]]:
        return get_grambank_features(coded_only=coded_only)

    def discrepancies(self) -> list[dict[str, str]]:
        return list(SOURCE_DISCREPANCIES)
