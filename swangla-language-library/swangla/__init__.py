"""Swangla Language Python Library (v0.7.0).

Scientifically responsible computational linguistics and digital language
preservation library for the Swangla-associated variety of Pattani / Manchad
(Glottocode: ``patt1248``, ISO 639-3: ``lae``), Pattan Valley, Lahaul & Spiti.
"""

from .alphabet import Alphabet, Transliterator
from .api import Dictionary
from .archive import ARCHIVE_CATEGORIES, ArchiveDocument, CulturalArchive
from .community import CommunitySubmissionStore
from .corpus import CORPUS_DATASETS, CorpusManager, CorpusRecord
from .dictionary import (
    DictionaryEntry,
    DictionaryStore,
    SEMANTIC_CATEGORIES,
    SQLiteDictionaryStore,
    VALID_VARIETY_SCOPES,
    VALID_VERIFICATION_STATUSES,
    VOCABULARY_TARGET,
    VocabRecord,
    acquisition_breakdown,
    format_swg_id,
    import_from_sqlite,
)
from .grammar import Grammar
from .learning import Learner, LearningCurriculum
from .fieldwork import (
    FieldworkSessionManager,
    SentenceCollector,
    SpeakerRegistry,
    VillageRegistry,
    VocabularyCollector,
)
from .research import (
    DialectComparator,
    MorphologicalRuleRegistry,
    PhonologicalPatternAnalyzer,
    ResearchSuite,
    VillageDialectResearch,
    generate_quality_report,
)
from .sentences import Conversations, Phrases, Proverbs, Questions, Sentences
from .speech import (
    ASR_MODEL_STATUS,
    AudioLinkManager,
    AudioManager,
    PRONUNCIATION_SCORING_STATUS,
    PhonemeAnnotator,
    PronunciationReference,
    RecordingManager,
    SpeechDataset,
    TranscriptionStore,
)
from .translation import (
    Aligner,
    BilingualDictionary,
    MT_MODEL_STATUS,
    TerminologyManager,
    TranslationEvaluator,
    TranslationMemory,
)
from .verification import ReviewQueue, Reviewer, ReviewerRegistry

__version__ = "0.7.0"
__language_name__ = "Pattani / Manchad (Swangla-associated variety)"
__glottocode__ = "patt1248"
__iso639_3__ = "lae"

__all__ = [
    "__version__",
    "__language_name__",
    "__glottocode__",
    "__iso639_3__",
    "ASR_MODEL_STATUS",
    "ARCHIVE_CATEGORIES",
    "Aligner",
    "Alphabet",
    "ArchiveDocument",
    "AudioLinkManager",
    "AudioManager",
    "BilingualDictionary",
    "CORPUS_DATASETS",
    "CommunitySubmissionStore",
    "Conversations",
    "CorpusManager",
    "CorpusRecord",
    "CulturalArchive",
    "DialectComparator",
    "Dictionary",
    "DictionaryEntry",
    "DictionaryStore",
    "FieldworkSessionManager",
    "Grammar",
    "Learner",
    "LearningCurriculum",
    "MT_MODEL_STATUS",
    "MorphologicalRuleRegistry",
    "PRONUNCIATION_SCORING_STATUS",
    "PhonemeAnnotator",
    "PhonologicalPatternAnalyzer",
    "Phrases",
    "PronunciationReference",
    "Proverbs",
    "Questions",
    "RecordingManager",
    "ResearchSuite",
    "ReviewQueue",
    "Reviewer",
    "ReviewerRegistry",
    "SEMANTIC_CATEGORIES",
    "SQLiteDictionaryStore",
    "SentenceCollector",
    "Sentences",
    "SpeakerRegistry",
    "SpeechDataset",
    "TerminologyManager",
    "TranscriptionStore",
    "TranslationEvaluator",
    "TranslationMemory",
    "Transliterator",
    "VALID_VARIETY_SCOPES",
    "VALID_VERIFICATION_STATUSES",
    "VOCABULARY_TARGET",
    "VillageDialectResearch",
    "VillageRegistry",
    "VocabRecord",
    "VocabularyCollector",
    "acquisition_breakdown",
    "format_swg_id",
    "generate_quality_report",
    "import_from_sqlite",
]
