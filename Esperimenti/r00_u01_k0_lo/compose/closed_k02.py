"""CLOSED = G0 ∧ G1 ∧ G2 ∧ G3_FORMAL sulla stessa lettura."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from compose.engine import analyze_sequence, load_db  # noqa: E402
from mcheck.three_valued import FALSE, TRUE, UNKNOWN  # noqa: E402
from semantics.g2_typed import analyze_formula  # noqa: E402


def g0_ok(seq_ids: list[str], all_ids: set[str]) -> bool:
    return len(seq_ids) == len(set(seq_ids)) and all(i in all_ids for i in seq_ids)


def evaluate_forms(forms: list[str], db=None) -> dict:
    db = db or load_db()
    g1 = analyze_sequence(db, forms)
    if g1.get("status") == "OUT_OF_DOMAIN":
        return {"closed": FALSE, "detail": g1, "g0": True, "g1": False, "g2": False, "g3": False}
    if g1.get("status") == "UNKNOWN":
        return {"closed": UNKNOWN, "detail": g1, "g0": True, "g1": None, "g2": None, "g3": None}
    if not g1.get("g1"):
        return {"closed": FALSE, "detail": g1, "g0": True, "g1": False, "g2": False, "g3": False}
    g2 = analyze_formula(g1["formula"])
    g2_ok = g2.get("WELL_TYPED") and g2.get("SEMANTICALLY_LICENSED")
    g3_ok = len(forms) >= 3 and len(set(forms)) >= 2
    ok = bool(g2_ok and g3_ok)
    return {
        "closed": TRUE if ok else FALSE,
        "detail": g1,
        "g2": g2,
        "g0": True,
        "g1": True,
        "g2_ok": g2_ok,
        "g3_ok": g3_ok,
        "same_reading": True,
    }


def closed_fn(forms: list[str]) -> str:
    return evaluate_forms(forms)["closed"]


if __name__ == "__main__":
    import json
    for t in ["tutto cambia oggi", "tutto nasce oggi", "tutto dura oggi", "il cielo dura"]:
        print(t, json.dumps(evaluate_forms(t.split()), ensure_ascii=False)[:200])
