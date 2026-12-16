"""Valenza famiglia S02 — frame sul verbo (slot rhombus), non sulla prima parola."""
from __future__ import annotations

from typing import Any

from symbolic.valence_rules import (
    INTRANSITIVE_NO_OD_LEMMAS,
    TRANSITIVE_OD_EVIDENCE,
    lemma_from_readings,
)

RULE_ID = "S02_FUTURE_OD_V1"


def check_future_od_frame(
    verb_form: str,
    *,
    readings: list[dict] | None = None,
) -> dict[str, Any]:
    rs = list(readings or [])
    if not rs:
        try:
            from symbolic.morph_lock import readings as morph_readings

            rs = morph_readings(verb_form)
        except Exception:  # noqa: BLE001
            rs = []
    base = {
        "level": "valence",
        "surface": verb_form,
        "rule_id": RULE_ID,
        "source": "valence_rules_s02",
        "slot": "future_verb",
        "not_semantic_pass": True,
        "productive_ok": True,
    }
    if not rs:
        return {**base, "status": "UNKNOWN", "reason": "verb_form_unknown"}
    lemma = lemma_from_readings(rs, prefer_ver=True)
    if not lemma:
        return {**base, "status": "UNKNOWN", "reason": "no_ver_lemma"}
    if lemma in INTRANSITIVE_NO_OD_LEMMAS:
        return {**base, "status": "FAIL", "reason": "intransitive", "lemma": lemma}
    if lemma in TRANSITIVE_OD_EVIDENCE:
        return {
            **base,
            "status": "PASS",
            "reason": "positive_od_evidence",
            "lemma": lemma,
            "pass_kind": "DOCUMENTED_OD_EVIDENCE",
        }
    return {**base, "status": "UNKNOWN", "reason": "no_positive_od_evidence", "lemma": lemma}
