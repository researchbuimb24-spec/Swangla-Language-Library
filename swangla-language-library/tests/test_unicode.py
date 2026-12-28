"""Tests for Unicode normalization and diacritic folding."""

from __future__ import annotations

import unicodedata

from swangla.dictionary import DictionaryStore
from swangla.unicode_utils import fold_diacritics, is_nfc, normalize_nfc, normalize_nfd, normalize_search_key


def test_nfc_and_nfd_roundtrip() -> None:
    nfd = unicodedata.normalize("NFD", "Manchāṭī")
    assert not is_nfc(nfd)
    nfc = normalize_nfc(f"  {nfd}  ")
    assert is_nfc(nfc)
    assert nfc == "Manchāṭī"
    assert normalize_nfd(nfc) == nfd


def test_fold_diacritics_and_search_key() -> None:
    assert fold_diacritics("Manchāṭī") == "manchati"
    assert fold_diacritics("Paṭnī") == "patni"
    assert normalize_search_key("Ma shut’") == "ma shut"
    assert normalize_search_key("Me-tsi-mi") == "metsimi"


def test_all_dictionary_headwords_are_nfc() -> None:
    store = DictionaryStore()
    for entry in store.load():
        assert is_nfc(entry.headword), f"{entry.id} headword not NFC"
