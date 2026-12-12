"""Prove empiriche setaccio fase 1 (pacchetto deciso 2026-12-12)."""
from __future__ import annotations

from studio.services import editorial_classify as EC
from studio.services import vocab_frequency as VF
from studio.services import vocab_service as VS


def test_digits_and_symbols_excluded():
    r = EC.classify_form_editorial("123", [])
    assert r["status"] == "ESCLUSA"
    r2 = EC.classify_form_editorial(":-)", [])
    assert r2["status"] == "ESCLUSA"


def test_npr_contextual_not_auto_ammessa():
    r = EC.classify_form_editorial("Mario", ["NPR"])
    assert r["status"] == "CONTESTUALE"
    assert r["status"] != "AMMESSA"


def test_morph_tag_abl_excluded():
    r = EC.classify_form_editorial("xyz", ["ABL"])
    assert r["status"] == "ESCLUSA"


def test_italian_candidate_da_valutare():
    r = EC.classify_form_editorial("cane", ["NOUN-M:s"])
    assert r["status"] == "DA_VALUTARE"
    assert EC.POLICY_ID.endswith("v3")


def test_frequency_never_hard_excludes():
    pref = VF.frequency_preference("cane")
    assert pref.get("hard_exclude") is False
    assert pref.get("role") == "soft_preference"


def test_vocab_card_has_status_and_freq_fields():
    card = VS._card_from_rows("cane", [("cane", "cane", "NOUN-M:s")], bl=set())
    assert "editorial_status" in card
    assert card["editorial_status"] == "DA_VALUTARE"
    assert "freq_zipf" in card
    assert card.get("freq_note")
