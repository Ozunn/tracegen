"""CLOSED K0.3 = G0∧G1∧G2∧G3_FORMAL; db del bundle attivo."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from compose.engine_k03 import analyze_sequence  # noqa: E402
from lexobj.loader_v3 import LexDB, load_db  # noqa: E402
from mcheck.three_valued import FALSE, TRUE, UNKNOWN  # noqa: E402

_DB: LexDB | None = None


def set_db(db: LexDB | None) -> None:
    global _DB
    _DB = db


def get_db() -> LexDB:
    return _DB if _DB is not None else load_db()


def evaluate_forms(forms: list[str], db: LexDB | None = None) -> dict:
    db = db or get_db()
    g1 = analyze_sequence(db, forms)
    if g1.get("status") == "OUT_OF_DOMAIN":
        return {"closed": FALSE, "detail": g1}
    if g1.get("status") == "UNKNOWN":
        return {"closed": UNKNOWN, "detail": g1}
    if g1.get("status") != "PASS_IN_DOMAIN":
        return {"closed": FALSE, "detail": g1}
    g3 = len(forms) >= 3 and len(set(forms)) >= 2
    ok = bool(g1.get("g1") and g1.get("g2", {}).get("WELL_TYPED") and g1.get("g2", {}).get("SEMANTICALLY_LICENSED") and g3)
    return {"closed": TRUE if ok else FALSE, "detail": g1, "g3_ok": g3}


def closed_fn(forms: list[str]) -> str:
    return evaluate_forms(forms)["closed"]


def closed_fn_for(db: LexDB):
    def fn(forms: list[str]) -> str:
        return evaluate_forms(forms, db=db)["closed"]
    return fn
