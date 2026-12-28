# Audio-Linked Community Collection (`swangla.speech.community_linking`)

Extends `swangla.speech` with `AudioLinkManager` and `AudioLinkRecord`:

- Links WAV/FLAC files (with real `AudioManager` metadata & SHA-256 checksums) to `dictionary_entry` or `sentence` IDs.
- Enforces explicit speaker consent (`RecordingConsentError`) and `"Anonymous contributor"` redaction when public attribution is not permitted.
- Captures recording quality metadata (`noise_level`, `clipping_detected`, `quality_rating`) and review status (`pending_review`, `approved`, `rejected`, `needs_re_recording`).
- Exports JSON/CSV manifests clearly marking:
  - `asr_model_status = "no_trained_model_available"`
  - `pronunciation_scoring_status = "not_implemented"`
