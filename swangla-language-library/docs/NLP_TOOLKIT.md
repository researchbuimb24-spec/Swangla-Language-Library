# NLP Toolkit (`swangla.nlp`)

All NLP components are deterministic, configurable, Python-native (zero external runtime dependencies), and explicitly state their linguistic limitations.

## Modules

- **`Normalizer`** (`swangla/nlp/normalizer.py`): NFC/NFD normalization, whitespace collapsing, smart-quote handling preserving historical `’` markers (`tot’`, `shut’`), optional case/diacritic folding.
- **`Tokenizer`** (`swangla/nlp/tokenizer.py`): Unicode-aware regex tokenizer preserving diacritics, superscript vowels (`tᵘrui`, `tᵃrāb-tsi`), optional hyphenated suffixes (`ghar-rang`, `do-r-tsi`), and Devanagari danda punctuation (`।`, `॥`).
- **`SentenceSplitter`** (`swangla/nlp/sentence_splitter.py`): Segments Latin and Devanagari punctuation with abbreviation protection.
- **`WordFrequencyAnalyzer`** (`swangla/nlp/word_frequency.py`): Token counts, top-N, hapax legomena, and type-token ratio (TTR).
- **`MorphologicalAnalyzer`** (`swangla/nlp/morphological_analyzer.py`): Conservative rule-based candidate analyzer grounded strictly in documented **LSI (1909)** affixes (`ma-`, `tha-`, `-rang`, `-ring`, `-dzi`, `-tsi`, `-bi`, `-tu`, `-re`, `-de`, `-ga`, `-na`, `-ni`, plus Chamba Lāhuḷī `-doty`, `-ari`, `-phi`, `-di`, `-du`, `-r`, `-z`). Every result is tagged `rule_based_candidate`.
- **`TransliterationEngine`** (`swangla/nlp/transliteration_engine.py`): Batch-friendly Roman → approximate IPA → provisional Devanagari helpers. All outputs remain flagged provisional pending community review.
- **`CorpusAnalyzer`** (`swangla/nlp/corpus_analyzer.py`): Aggregates token, sentence, dialect, TTR, hapax, and verification counts across corpus records.
- **`SearchEngine`** (`swangla/nlp/search_engine.py`): Cross-resource search across JSON/SQLite dictionaries, sentences, questions, and phrases.

## Limitations

- No statistical/neural parser or POS tagger is claimed.
- `MorphologicalAnalyzer` covers only hyphenated surface affixes attested in LSI (1909); it does not model undocumented verbal stem alternations, tone, or modern village paradigms.
- `SentenceSplitter` requires explicit punctuation and cannot reliably segment raw unpunctuated oral transcripts.
- `TransliterationEngine` is a heuristic search/display aid, never a replacement for `original_transcription` or community-verified spelling.
