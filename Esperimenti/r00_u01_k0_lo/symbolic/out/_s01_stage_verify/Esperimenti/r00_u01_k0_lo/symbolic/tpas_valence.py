"""Valenza T-PAS sperimentale S00 — non requisito produttivo."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

DATA = (
    Path(__file__).resolve().parents[1] / "data" / "tpas" / "tpas_s00_frames.json"
)


@lru_cache(maxsize=1)
def load_frames() -> dict[str, Any]:
    if not DATA.is_file():
        raise FileNotFoundError(f"missing T-PAS subset: {DATA}")
    with DATA.open(encoding="utf-8") as f:
        return json.load(f)


def surface_lemma(surface: str) -> str | None:
    frames = load_frames()
    return (frames.get("surface_to_lemma") or {}).get(surface)


def check_nominal_object(surface_verb: str) -> dict[str, Any]:
    """
    Assenza lemma/evidenze -> UNKNOWN (non FAIL).
    PASS sperimentale se pattern OD nominale nel subset.
    OD != validazione di ogni sostantivo; non G_sem.
    """
    try:
        frames = load_frames()
    except FileNotFoundError as exc:
        return {
            "level": "valence",
            "status": "UNKNOWN",
            "reason": "tpas_subset_missing",
            "detail": str(exc),
            "experimental": True,
            "productive_required": False,
            "source": "T-PAS",
        }
    meta = frames.get("meta") or {}
    lemma = surface_lemma(surface_verb)
    if not lemma:
        return {
            "level": "valence",
            "status": "UNKNOWN",
            "reason": "surface_not_in_tpas_map",
            "surface": surface_verb,
            "source": "T-PAS",
            "experimental": True,
            "productive_required": False,
            "license_status": meta.get("license_status") or "LICENSE_UNKNOWN",
            "note": "assenza dalla mappa subset != incompatibilità dimostrata",
        }
    verb = (frames.get("verbs") or {}).get(lemma)
    if not verb:
        return {
            "level": "valence",
            "status": "UNKNOWN",
            "reason": "lemma_missing_in_subset",
            "lemma": lemma,
            "source": "T-PAS",
            "experimental": True,
            "productive_required": False,
            "license_status": meta.get("license_status") or "LICENSE_UNKNOWN",
        }
    ok = bool(verb.get("allows_nominal_object"))
    matching = [
        p.get("pattern_string")
        for p in (verb.get("patterns") or [])
        if (p.get("no_object") is False)
        and p.get("object_semtypes")
        and not p.get("idiom")
    ]
    return {
        "level": "valence",
        "status": "PASS" if ok else "FAIL",
        "source": "T-PAS",
        "lemma": lemma,
        "tpas_id": verb.get("tpas_id"),
        "allows_nominal_object": ok,
        "matching_patterns": matching,
        "license": meta.get("license"),
        "license_status": meta.get("license_status") or meta.get("license"),
        "experimental": True,
        "productive_required": False,
        "pass_kind": "EXPERIMENTAL_TPAS" if ok else None,
        "not_semantic_pass": True,
        "note": (
            "PASS sperimentale subset LICENSE_UNKNOWN; "
            "non requisito produttivo; OD != ogni sostantivo; non G_sem"
        ),
    }
