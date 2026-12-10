"""Decomposizione generale di forme articolate / elise / clitici (D02-B)."""
from __future__ import annotations

import re
from typing import Any

# Tabelle generali (non esempi puntuali)
PREP_ART = {
    "del": ("di", "il"), "dello": ("di", "lo"), "della": ("di", "la"),
    "dei": ("di", "i"), "degli": ("di", "gli"), "delle": ("di", "le"),
    "nel": ("in", "il"), "nello": ("in", "lo"), "nella": ("in", "la"),
    "nei": ("in", "i"), "negli": ("in", "gli"), "nelle": ("in", "le"),
    "al": ("a", "il"), "allo": ("a", "lo"), "alla": ("a", "la"),
    "ai": ("a", "i"), "agli": ("a", "gli"), "alle": ("a", "le"),
    "dal": ("da", "il"), "dallo": ("da", "lo"), "dalla": ("da", "la"),
    "dai": ("da", "i"), "dagli": ("da", "gli"), "dalle": ("da", "le"),
    "sul": ("su", "il"), "sullo": ("su", "lo"), "sulla": ("su", "la"),
    "sui": ("su", "i"), "sugli": ("su", "gli"), "sulle": ("su", "le"),
}

ELISION_PREP = {
    "dell'": ("di", "l'"), "nell'": ("in", "l'"), "all'": ("a", "l'"),
    "dall'": ("da", "l'"), "sull'": ("su", "l'"), "coll'": ("con", "l'"),
}

CLITIC_SUFFIXES = ("melo", "telo", "glielo", "cele", "sene", "mene",
                   "mi", "ti", "si", "ci", "vi", "lo", "la", "li", "le", "ne")


def decompose_printed(form: str, morph_analyze=None) -> dict[str, Any]:
    """Regole generali. morph_analyze(surface)->analyses opzionale per clitici."""
    f = form.casefold().strip()
    printed = form
    if f in PREP_ART:
        prep, art = PREP_ART[f]
        return {
            "printed_form": printed,
            "kind": "PREP_ART",
            "syntactic_words": [
                {"form": prep, "upos": "ADP"},
                {"form": art, "upos": "DET"},
            ],
            "status": "DECOMPOSED",
        }
    for pref, (prep, art) in ELISION_PREP.items():
        if f.startswith(pref) and len(f) > len(pref):
            noun = f[len(pref) :]
            return {
                "printed_form": printed,
                "kind": "PREP_ART_ELISION",
                "syntactic_words": [
                    {"form": prep, "upos": "ADP"},
                    {"form": "l'", "upos": "DET"},
                    {"form": noun, "upos": "NOUN"},
                ],
                "status": "DECOMPOSED",
            }
    if f.startswith("l'") and len(f) > 2:
        return {
            "printed_form": printed,
            "kind": "DET_ELISION",
            "syntactic_words": [
                {"form": "l'", "upos": "DET"},
                {"form": f[2:], "upos": "NOUN"},
            ],
            "status": "DECOMPOSED",
        }
    if f.startswith("un'") and len(f) > 3:
        return {
            "printed_form": printed,
            "kind": "DET_ELISION",
            "syntactic_words": [
                {"form": "un'", "upos": "DET"},
                {"form": f[3:], "upos": "NOUN"},
            ],
            "status": "DECOMPOSED",
        }
    # clitici su infinito: richiede verifica del verbo base
    for suf in sorted(CLITIC_SUFFIXES, key=len, reverse=True):
        if f.endswith(suf) and len(f) > len(suf) + 2:
            stem = f[: -len(suf)]
            # ricostruzione infinito tipica: ascoltar+ci, lasciar+si
            candidates = []
            if stem.endswith("ar") or stem.endswith("er") or stem.endswith("ir"):
                candidates.append(stem + "e")
            if stem.endswith("r"):
                candidates.append(stem + "e")
            base = None
            if morph_analyze:
                for c in candidates:
                    an = morph_analyze(c)
                    if any(
                        str(a.get("raw", "")).startswith("VER") and "inf" in str(a.get("raw", ""))
                        for a in an
                    ):
                        base = c
                        break
            if base or candidates:
                return {
                    "printed_form": printed,
                    "kind": "V_INF_CLITIC",
                    "syntactic_words": [
                        {"form": base or (candidates[0] if candidates else stem), "upos": "VERB"},
                        {"form": suf, "upos": "PRON", "feats": "Clitic=Yes"},
                    ],
                    "status": "DECOMPOSED" if base else "HYPOTHETICAL",
                    "verified_base": bool(base),
                }
    return {"printed_form": printed, "kind": "ATOMIC", "status": "ATOMIC", "syntactic_words": [{"form": f}]}
