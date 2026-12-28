"""Speech and pronunciation technology modules (no unverified ASR claims)."""

from .audio_manager import AudioError, AudioManager, AudioMetadata, SUPPORTED_AUDIO_FORMATS
from .community_linking import (
    AudioLinkManager,
    AudioLinkRecord,
    PRONUNCIATION_SCORING_STATUS,
    VALID_REVIEW_STATUSES,
    VALID_TARGET_TYPES,
)
from .phoneme_analyzer import PhonemeAnnotation, PhonemeAnnotator
from .pronunciation import PronunciationRef, PronunciationReference
from .recording_manager import RecordingConsentError, RecordingManager, RecordingRecord
from .speech_dataset import ASR_MODEL_STATUS, SpeechDataset
from .transcription import TranscriptionRecord, TranscriptionStore

__all__ = [
    "ASR_MODEL_STATUS",
    "AudioError",
    "AudioLinkManager",
    "AudioLinkRecord",
    "AudioManager",
    "AudioMetadata",
    "PRONUNCIATION_SCORING_STATUS",
    "PhonemeAnnotation",
    "PhonemeAnnotator",
    "PronunciationRef",
    "PronunciationReference",
    "RecordingConsentError",
    "RecordingManager",
    "RecordingRecord",
    "SUPPORTED_AUDIO_FORMATS",
    "SpeechDataset",
    "TranscriptionRecord",
    "TranscriptionStore",
    "VALID_REVIEW_STATUSES",
    "VALID_TARGET_TYPES",
]
