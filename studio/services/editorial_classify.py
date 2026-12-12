"""Classificazione editoriale strutturale Morph-it (setaccio oracolo).

Stati: AMMESSA | CONTESTUALE | DA_VALUTARE | ESCLUSA.
Niente AMMESSA automatica. Frequenza = preferenza altrove, non qui.
v3: + interiezioni INT + composti con trattino (libro-oracolo).
"""
from __future__ import annotations

import sqlite3
import time
from collections import Counter
from pathlib import Path
from typing import Any

from studio.services import vocab_blacklist as VB
from studio.services import vocab_sieve as SIEVE

_LAB = Path(__file__).resolve().parents[2] / "Esperimenti" / "r00_u01_k0_lo"
_MORPH = _LAB / "p3c" / "data" / "morphit_048.sqlite"

POLICY_ID = "editorial_classify_structural_v3"

# Rumore strutturale (kinds da vocab_blacklist)
_STRUCT_EXCLUDE = frozenset(
    {"symbols", "digits", "emoticons", "special", "non_italian"}
)
# Contesto: non ammessi in automatico
_STRUCT_CONTEXT = frozenset({"proper_names", "english_ish"})

# Etichette Morph-it tipiche da escludere (pratica esterna + docs Morph-it)
_TAG_EXCLUDE_MARKERS = (
    "ABL",
    "PON",
    "SYM",
    "SENT",
    "SMI",
)
_TAG_CONTEXT_MARKERS = ("NPR",)


def _tags_hit(tags: list[str], markers: tuple[str, ...]) -> bool:
    for t in tags or []:
        u = (t or "").upper()
        for m in markers:
            if m in u:
                return True
    return False


def classify_form_editorial(form: str, tags: list[str] | None = None) -> dict[str, Any]:
    tags = tags or []
    kinds = VB.classify_form(form, tags)
    if _tags_hit(tags, _TAG_EXCLUDE_MARKERS) or any(
        k in _STRUCT_EXCLUDE for k in kinds
    ):
        return {
            "form": form,
            "status": "ESCLUSA",
            "reason_code": "structural_noise",
            "kinds": kinds,
            "policy": POLICY_ID,
            "semantic_judged": False,
        }
    if SIEVE.is_interjection_tags(tags):
        return {
            "form": form,
            "status": "ESCLUSA",
            "reason_code": "morph_interjections",
            "kinds": kinds,
            "policy": POLICY_ID,
            "semantic_judged": False,
        }
    if SIEVE.is_hyphen_compound(str(form)):
        return {
            "form": form,
            "status": "ESCLUSA",
            "reason_code": "hyphen_compounds",
            "kinds": kinds,
            "policy": POLICY_ID,
            "semantic_judged": False,
        }
    if _tags_hit(tags, _TAG_CONTEXT_MARKERS) or any(
        k in _STRUCT_CONTEXT for k in kinds
    ):
        return {
            "form": form,
            "status": "CONTESTUALE",
            "reason_code": "needs_context",
            "kinds": kinds,
            "policy": POLICY_ID,
            "semantic_judged": False,
        }
    if "italian_word" in kinds:
        return {
            "form": form,
            "status": "DA_VALUTARE",
            "reason_code": "italian_candidate_not_auto_admitted",
            "kinds": kinds,
            "policy": POLICY_ID,
            "semantic_judged": False,
            "note": "Non AMMESSA di default; richiede policy/evidenza",
        }
    return {
        "form": form,
        "status": "DA_VALUTARE",
        "reason_code": "unknown_shape",
        "kinds": kinds,
        "policy": POLICY_ID,
        "semantic_judged": False,
    }


def classify_inventory_sample(
    *,
    limit: int = 5000,
    offset: int = 0,
) -> dict[str, Any]:
    """Campione Morph-it (non dump completo in RAM)."""
    if not _MORPH.is_file():
        return {"ok": False, "reason": "morphit_missing", "path": str(_MORPH)}
    con = sqlite3.connect(f"file:{_MORPH.as_posix()}?mode=ro", uri=True)
    try:
        total = con.execute("SELECT COUNT(DISTINCT form) FROM morph").fetchone()[0]
        rows = con.execute(
            "SELECT form, GROUP_CONCAT(tag, '|') FROM morph "
            "GROUP BY form ORDER BY form LIMIT ? OFFSET ?",
            (int(limit), int(offset)),
        ).fetchall()
    finally:
        con.close()
    counts: Counter[str] = Counter()
    examples: dict[str, list[str]] = {
        "ESCLUSA": [],
        "CONTESTUALE": [],
        "DA_VALUTARE": [],
        "AMMESSA": [],
    }
    for form, tags_s in rows:
        tags = [t for t in (tags_s or "").split("|") if t]
        r = classify_form_editorial(str(form), tags)
        st = r["status"]
        counts[st] += 1
        if len(examples[st]) < 20:
            examples[st].append(str(form))
    return {
        "ok": True,
        "policy": POLICY_ID,
        "morph_forms_total": int(total),
        "sampled": len(rows),
        "offset": int(offset),
        "limit": int(limit),
        "counts": dict(counts),
        "examples": examples,
        "ammessa_auto": 0,
        "note": "AMMESSA non assegnata da regole strutturali; richiede evidenza",
        "created": time.time(),
    }
