"""
Checker valenziale S01 — regole originali documentate (non T-PAS).

Frame S01: V.ind.pres.2s + ADV + ADJ.fp + NOUN.fp
interpreta lo slot cerchio come oggetto nominale tipico del verbo.

Fonte: grammatica scolastica IT (transitivi vs inaccusativi/inergativi
senza OD nel frame dichiarato). Non usa dati LICENSE_UNKNOWN.
Non e' G_sem / giudizio editoriale.
"""
from __future__ import annotations

from typing import Any

# Lemmi che nel frame S01 NON ammettono OD nominale tipico.
INTRANSITIVE_NO_OD_LEMMAS = frozenset(
    {
        "dormire",
        "correre",
        "nascere",
        "morire",
        "arrivare",
        "partire",
        "andare",
        "venire",
        "uscire",
        "entrare",
        "cadere",
        "restare",
        "rimanere",
        "sorridere",
        "piangere",
        "ridere",
    }
)

RULE_ID = "S01_OD_FRAME_V1"
RULE_DOC = (
    "Se il lemma verbale e' in INTRANSITIVE_NO_OD_LEMMAS, "
    "il frame con NOUN come OD e' FAIL. "
    "Se il lemma e' sconosciuto (nessuna lettura VER), UNKNOWN. "
    "Altrimenti PASS euristico di frame (non prova su ogni sostantivo)."
)


def lemma_from_readings(readings: list[dict], *, prefer_ver: bool = True) -> str | None:
    if not readings:
        return None
    if prefer_ver:
        for r in readings:
            tag = (r.get("tag") or "")
            if tag.startswith("VER:"):
                return r.get("lemma")
    return readings[0].get("lemma")


def check_od_frame(
    verb_form: str,
    *,
    readings: list[dict] | None = None,
) -> dict[str, Any]:
    """
    - verbo compatibile OD (non in lista intransitivi) -> PASS
    - intransitivo noto -> FAIL
    - sconosciuto -> UNKNOWN
    """
    rs = list(readings or [])
    if not rs:
        # lookup Morph-it se possibile
        try:
            from symbolic.morph_lock import readings as morph_readings

            rs = morph_readings(verb_form)
        except Exception:  # noqa: BLE001
            rs = []
    if not rs:
        return {
            "level": "valence",
            "status": "UNKNOWN",
            "reason": "verb_form_unknown",
            "surface": verb_form,
            "rule_id": RULE_ID,
            "source": "valence_rules_s01",
            "productive_ok": True,
            "not_semantic_pass": True,
            "note": RULE_DOC,
        }
    lemma = lemma_from_readings(rs, prefer_ver=True)
    if not lemma:
        return {
            "level": "valence",
            "status": "UNKNOWN",
            "reason": "no_ver_lemma",
            "surface": verb_form,
            "rule_id": RULE_ID,
            "source": "valence_rules_s01",
            "productive_ok": True,
            "not_semantic_pass": True,
            "note": RULE_DOC,
        }
    if lemma in INTRANSITIVE_NO_OD_LEMMAS:
        return {
            "level": "valence",
            "status": "FAIL",
            "reason": "intransitive_no_od_in_s01_frame",
            "surface": verb_form,
            "lemma": lemma,
            "rule_id": RULE_ID,
            "source": "valence_rules_s01",
            "productive_ok": True,
            "not_semantic_pass": True,
            "note": RULE_DOC,
        }
    return {
        "level": "valence",
        "status": "PASS",
        "reason": "not_listed_intransitive_od_frame",
        "surface": verb_form,
        "lemma": lemma,
        "rule_id": RULE_ID,
        "source": "valence_rules_s01",
        "pass_kind": "HEURISTIC_OD_FRAME",
        "productive_ok": True,
        "not_semantic_pass": True,
        "note": RULE_DOC + " PASS != ogni sostantivo accettabile.",
    }
