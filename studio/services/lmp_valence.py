"""Valenza T-PAS → obblighi di stato (fase 4 strato 3). UNKNOWN non inventa."""
from __future__ import annotations

import json
import sqlite3
from functools import lru_cache
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "Evergreen" / "LMP" / "acquired" / "lmp_sources.sqlite"


def db_ready() -> bool:
    return DB.is_file()


@lru_cache(maxsize=1)
def _con() -> sqlite3.Connection | None:
    if not db_ready():
        return None
    return sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)


@lru_cache(maxsize=4096)
def patterns_for_lemma(lemma: str) -> tuple[dict[str, Any], ...]:
    lem = str(lemma or "").strip().casefold()
    if not lem:
        return tuple()
    con = _con()
    if con is None:
        return tuple()
    row = con.execute(
        "SELECT patterns_json FROM tpas_verb WHERE lemma=?",
        (lem,),
    ).fetchone()
    if not row:
        return tuple()
    try:
        pats = json.loads(row[0] or "[]")
    except json.JSONDecodeError:
        return tuple()
    return tuple(p for p in pats if isinstance(p, dict))


def valence_for_lemma(lemma: str) -> dict[str, Any]:
    """Snapshot valenza: solo fatti T-PAS; senza lemma in indice → UNKNOWN."""
    lem = str(lemma or "").strip().casefold()
    pats = list(patterns_for_lemma(lem)) if lem else []
    if not pats:
        return {
            "status": "UNKNOWN",
            "source": "tpas_sketch",
            "lemma": lem,
            "pattern_n": 0,
            "object_mode": None,
            "object_required": None,
            "transitivity": None,
            "obligations_open": [],
            "note": "no_tpas_patterns",
        }
    objs = [not bool(p.get("no_object")) for p in pats]
    if all(objs):
        mode = "required"
        trans = "transitive"
        obs = ["needs_object"]
        obj_req = True
    elif not any(objs):
        mode = "forbidden"
        trans = "intransitive"
        obs = []
        obj_req = False
    else:
        mode = "optional"
        trans = "alternating"
        obs = []
        obj_req = False
    return {
        "status": "VALIDATED_SOURCE",
        "source": "tpas_sketch",
        "lemma": lem,
        "pattern_n": len(pats),
        "object_mode": mode,
        "object_required": obj_req,
        "transitivity": trans,
        "obligations_open": obs,
        "note": "tpas_patterns",
    }


def valence_for_token(token: dict[str, Any]) -> dict[str, Any]:
    """Usa primo lemma; solo se ruolo/tag suggeriscono verbo."""
    role = str(token.get("role") or "").upper()
    tags = [str(t) for t in (token.get("tags") or []) if t]
    upos = token.get("lmp_upos") or []
    if isinstance(upos, str):
        upos = [upos]
    is_verb = role == "VERB" or any(t.startswith("VER:") for t in tags) or (
        "VERB" in {str(x) for x in upos} or "AUX" in {str(x) for x in upos}
    )
    if not is_verb:
        return {
            "status": "NOT_APPLICABLE",
            "source": "tpas_sketch",
            "obligations_open": [],
            "note": "not_verb",
        }
    lemmas = [str(x) for x in (token.get("lemmas") or []) if x]
    form = str(token.get("form") or "")
    lemma = lemmas[0] if lemmas else form
    return valence_for_lemma(lemma)


def pool_valence_gate(pools: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    """Gate Mix: verbi T-PAS con oggetto obbligatorio richiedono pool NOUN non vuoto."""
    verbs = list(pools.get("VERB") or [])
    nouns = list(pools.get("NOUN") or [])
    required: list[str] = []
    optional_n = 0
    forbidden_n = 0
    unknown_n = 0
    validated_n = 0
    for t in verbs:
        val = t.get("lmp_valence")
        if not isinstance(val, dict):
            val = valence_for_token(t)
        st = str(val.get("status") or "")
        if st == "VALIDATED_SOURCE":
            validated_n += 1
        elif st == "UNKNOWN":
            unknown_n += 1
        mode = val.get("object_mode")
        if mode == "required":
            required.append(str(t.get("form") or val.get("lemma") or ""))
        elif mode == "optional":
            optional_n += 1
        elif mode == "forbidden":
            forbidden_n += 1
    ok = True
    reason = ""
    if required and not nouns:
        ok = False
        reason = "object_required_but_noun_pool_empty"
    return {
        "ok": ok,
        "reason": reason,
        "verbs_n": len(verbs),
        "nouns_n": len(nouns),
        "tpas_validated_n": validated_n,
        "tpas_unknown_n": unknown_n,
        "object_required_n": len(required),
        "object_optional_n": optional_n,
        "object_forbidden_n": forbidden_n,
        "required_sample": required[:12],
    }
