"""
Checker valenziale S01 — evidenza POSITIVA (non sola blacklist).

PASS solo se lemma in TRANSITIVE_OD_EVIDENCE (documentato).
FAIL se in INTRANSITIVE_NO_OD_LEMMAS.
UNKNOWN altrimenti (assenza di evidenza != PASS).

Fonte: grammatica scolastica IT + lemmi famiglia S00 documentati.
Non usa T-PAS LICENSE_UNKNOWN come fondamento produttivo.
Non e' G_sem / giudizio editoriale.
"""
from __future__ import annotations

from typing import Any

# Evidenza positiva: verbi che ammettono OD nominale nel frame S01.
TRANSITIVE_OD_EVIDENCE = frozenset(
    {
        "meritare",
        "desiderare",
        "cercare",
        "ascoltare",
        "aprire",
        "trovare",
        "dire",
        "ricordare",
        "seguire",
        "custodire",
        "vedere",
        "sentire",
        "leggere",
        "scrivere",
        "prendere",
        "lasciare",
        "chiedere",
        "portare",
        "mostrare",
        "conoscere",
        "capire",
        "amare",
        "odiare",
        "scegliere",
        "creare",
        "costruire",
        "distruggere",
        "guardare",
        "toccare",
        "usare",
        "mandare",
        "mantenere",
        "salutare",
        "cambiare",
        "garantire",
        "offrire",
        "ricevere",
        "perdere",
        "vincere",
        "pagare",
        "vendere",
        "comprare",
        "chiamare",
        "invitare",
        "aiutare",
        "fermare",
        "iniziare",
        "finire",
        "continuare",
        "preferire",
        "permettere",
        "impedire",
        "spiegare",
        "raccontare",
        "narrare",
        "citare",
        "descrivere",
        "disegnare",
        "preparare",
        "organizzare",
        "considerare",
        "valutare",
        "giudicare",
        "risolvere",
        "affrontare",
        "superare",
        "raggiungere",
        "abbandonare",
        "accogliere",
        "rifiutare",
        "accettare",
        "provare",
        "tentare",
        "studiare",
        "insegnare",
        "imparare",
        "scoprire",
        "inventare",
        "produrre",
        "generare",
        "causare",
        "evitare",
        "includere",
        "escludere",
        "contenere",
        "possedere",
        "ottenere",
        "richiedere",
        "domandare",
        "rispondere",
        "confermare",
        "negare",
        "affermare",
        "dichiarare",
        "annunciare",
        "promettere",
        "augurare",
        "desiderare",
        "scoprire",
        "trovare",
        "vedere",
    }
)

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
        "essere",
        "esistere",
        "divenire",
        "sembrare",
        "apparire",
    }
)

RULE_ID = "S01_OD_FRAME_V2_POSITIVE"
RULE_DOC = (
    "PASS richiede lemma in TRANSITIVE_OD_EVIDENCE (evidenza positiva). "
    "FAIL se intransitivo noto. "
    "UNKNOWN se assente evidenza (non trasformare in PASS). "
    "Copertura: solo sottoinsieme documentato; non grammatica italiana completa."
)
UNSUPPORTED = [
    "clitici OD",
    "dativo / OD preposizionale",
    "passivo",
    "causativi",
    "verbi a schema multiplo non in lista",
]


def lemma_from_readings(readings: list[dict], *, prefer_ver: bool = True) -> str | None:
    if not readings:
        return None
    if prefer_ver:
        for r in readings:
            tag = (r.get("tag") or "")
            if tag.startswith("VER:"):
                return r.get("lemma")
        return None  # lettura solo nominale/altro -> no lemma verbale
    return readings[0].get("lemma")


def check_od_frame(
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
        "source": "valence_rules_s01_v2",
        "productive_ok": True,
        "not_semantic_pass": True,
        "note": RULE_DOC,
        "unsupported_phenomena": list(UNSUPPORTED),
        "coverage": {
            "positive_n": len(TRANSITIVE_OD_EVIDENCE),
            "negative_n": len(INTRANSITIVE_NO_OD_LEMMAS),
            "complete_italian": False,
        },
    }
    if not rs:
        return {**base, "status": "UNKNOWN", "reason": "verb_form_unknown"}
    lemma = lemma_from_readings(rs, prefer_ver=True)
    if not lemma:
        return {
            **base,
            "status": "UNKNOWN",
            "reason": "no_ver_lemma_positive_evidence_absent",
            "readings_sample": [r.get("tag") for r in rs[:3]],
        }
    if lemma in INTRANSITIVE_NO_OD_LEMMAS:
        return {
            **base,
            "status": "FAIL",
            "reason": "intransitive_no_od_in_s01_frame",
            "lemma": lemma,
        }
    if lemma in TRANSITIVE_OD_EVIDENCE:
        return {
            **base,
            "status": "PASS",
            "reason": "positive_od_evidence_listed",
            "lemma": lemma,
            "pass_kind": "DOCUMENTED_OD_EVIDENCE",
            "note": RULE_DOC + " PASS != ogni sostantivo accettabile.",
        }
    return {
        **base,
        "status": "UNKNOWN",
        "reason": "no_positive_od_evidence",
        "lemma": lemma,
    }
