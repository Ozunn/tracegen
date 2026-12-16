"""G2 U01 — semantica formale tipizzata (no score estetici)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# tipi ammessi per predicati U01
PRED_TYPES = {
    "CAMBIA": ("ENTITY",),
    "NASCE": ("ENTITY",),
    "DURA": ("ENTITY",),
    "ASCOLTA": ("ENTITY",),
    "CURA": ("ENTITY", "ENTITY"),
    "LASCIA": ("ENTITY", "ENTITY"),
    "TROVA": ("ENTITY", "ENTITY"),
    "NASCONDE": ("ENTITY", "ENTITY"),
    "DIVENTA": ("ENTITY", "ENTITY"),
    "BE": ("ENTITY", "PROPERTY"),
}

ENTITY_FORMS = {
    "tempo", "silenzio", "dubbio", "pensiero", "cielo", "mondo", "sguardo",
    "memoria", "mente", "quiete", "paura", "terra", "strada", "distanza", "ferita",
}
PROP_FORMS = {"fragile", "grande", "nuovo", "nuova"}


def load_targets() -> list[dict]:
    rows = []
    for line in (ROOT / "data" / "REFORMULATIONS_U01.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def g1_to_pred(sem: list) -> tuple[str, tuple]:
    if not sem:
        return ("EMPTY", ())
    if sem[0] == "NOT":
        inner = g1_to_pred(sem[1:])
        return ("NOT", (inner,))
    if sem[0] == "BE":
        return ("BE", (sem[1], sem[2]))
    if len(sem) == 2:
        return (sem[0], (sem[1],))
    if len(sem) == 3:
        return (sem[0], (sem[1], sem[2]))
    if len(sem) == 4 and sem[2] in {"IN", "WITHOUT"}:
        return (sem[0], (sem[1], sem[2], sem[3]))
    return ("UNKNOWN", tuple(sem))


def typecheck(pred: tuple) -> dict:
    name, args = pred
    if name == "NOT":
        inner = typecheck(args[0])
        return {"ok": inner["ok"], "polarity": "NEG", "inner": inner}
    if name == "EMPTY":
        return {"ok": False, "reason": "empty"}
    if name not in PRED_TYPES and name not in {"ASCOLTA"}:
        # map verb tokens already uppercased from g1
        pass
    # normalize
    base = name
    if base in PRED_TYPES:
        expected = PRED_TYPES[base]
        if base == "BE":
            if len(args) != 2:
                return {"ok": False, "reason": "arity"}
            return {"ok": True, "pred": base, "args": args, "types": ("ENTITY", "PROPERTY")}
        if len(args) != len(expected):
            # allow PP forms as well-formed but marked
            if len(args) == 3 and args[1] in {"IN", "WITHOUT"}:
                return {"ok": True, "pred": base, "args": args, "types": ("ENTITY", "REL", "ENTITY")}
            return {"ok": False, "reason": "arity"}
        return {"ok": True, "pred": base, "args": args, "types": expected}
    if len(args) in (1, 2, 3):
        return {"ok": True, "pred": base, "args": args, "types": "UNCHECKED"}
    return {"ok": False, "reason": "unknown_pred"}


def classify_against_targets(surface: str, sem: list, targets: list[dict]) -> dict:
    for t in targets:
        if t["surface"].casefold() == surface.casefold():
            return {
                "class": "A_EQUIVALENT_TO_SOURCE_INTERPRETATION"
                if t["status"].startswith("EQUIVALENT")
                else "A_PARTIAL_SOURCE_INTERPRETATION",
                "concept_id": t["concept_id"],
                "formal_target": t["formal"],
            }
    # derived: well typed but not a target
    return {"class": "B_OR_C_DERIVED_OR_UNPROVEN", "concept_id": None}


def g3_formal(surface: str, sem: list) -> dict:
    """Policy formale minima — non profondita letteraria."""
    toks = surface.casefold().split()
    if len(toks) < 3:
        return {"PASS_POLICY_FORMAL": False, "reason": "incomplete"}
    if len(set(toks)) == 1:
        return {"PASS_POLICY_FORMAL": False, "reason": "degenerate_repeat"}
    if sem and sem[0] == "BE" and len(sem) == 3 and sem[1] == sem[2]:
        return {"PASS_POLICY_FORMAL": False, "reason": "tautology_model"}
    return {"PASS_POLICY_FORMAL": True, "reason": "ok", "PROFONDITA_LETTERARIA_DIMOSTRATA": False}


def analyze(g1_result: dict) -> dict:
    targets = load_targets()
    status = g1_result.get("status")
    if status != "VERIFIED_IN_DOMAIN":
        return {
            "g2_status": "INCOMPATIBLE" if status == "REJECTED_IN_DOMAIN" else "OUT_OF_DOMAIN",
            "g1": g1_result,
        }
    surface = " ".join(g1_result["tokens"])
    pred = g1_to_pred(g1_result.get("semantics") or [])
    tc = typecheck(pred)
    cls = classify_against_targets(surface, g1_result.get("semantics") or [], targets)
    pol = g3_formal(surface, g1_result.get("semantics") or [])
    if not tc.get("ok"):
        return {"g2_status": "ILL_TYPED", "typecheck": tc, "class": "D_INCOMPATIBLE", "g3": pol}
    return {
        "g2_status": "WELL_FORMED",
        "typecheck": tc,
        "reading_class": cls,
        "g3": pol,
        "surface": surface,
        "semantics": g1_result.get("semantics"),
    }
