# Community Research & Fieldwork Protocol (v0.7.0)

Use the blank templates under `templates/` — **never invent sample language data**.

1. **Consent first:** Complete [consent_record_template.json](../templates/consent_record_template.json) before recording or transcribing. Explain revocation rights.
2. **Linguistic identity:** Label variety carefully (`swangla_specific`, `general_manchati_pattani`, `chamba_lahuli`, `unknown`). Never mix Tinani, Bunan, Bodh/Bhoti, or Hindi into Pattani/Manchad.
3. **Vocabulary & meanings:** Use [vocabulary_template.csv](../templates/vocabulary_template.csv) or `.json`. Leave undocumented Hindi/IPA/POS fields blank (`null`).
4. **Sentences:** Use [sentence_template.csv](../templates/sentence_template.csv). Preserve original speaker phrasing.
5. **Audio:** Record lossless WAV or FLAC and register metadata via [audio_metadata_template.csv](../templates/audio_metadata_template.csv). Verify SHA-256 checksums.
6. **Cultural archive:** Songs, oral histories, folktales, and community literature require [cultural_archive_template.json](../templates/cultural_archive_template.json) with explicit copyright clearance.
7. **Review & promotion:** Submit → Authorized reviewer verifies → Admin runs promotion preview → Authorized promotion executes without altering historical LSI (1909) data.
