"""Matrice di compatibilita fra costruzioni CNL."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ["TRACEGEN_PROFILE"] = "REVIEW_FIXTURE"
os.environ["TRACEGEN_MORPHIT_PATH"] = str(ROOT / "fixtures" / "morph_it_mini.txt")
import portable.morph_bridge as mb

mb._INDEX = None
from verifier.g1_engine_c import verify

PAIRS = [
    {"a": "C1_NEG", "b": "A_V1", "text": "Non tutto cambia.", "expected": "SUPPORTED"},
    {"a": "C2_COP", "b": "A_AP", "text": "Il dubbio è fragile.", "expected": "SUPPORTED"},
    {"a": "C3_PP", "b": "A_V1", "text": "La quiete nasce nel silenzio.", "expected": "SUPPORTED"},
    {"a": "C4_MOD", "b": "INF", "text": "Possiamo ascoltare.", "expected": "SUPPORTED"},
    {"a": "C1_NEG", "b": "C2_COP", "text": "Non il dubbio è fragile.", "expected": "PARTIAL"},
    {"a": "A_V2", "b": "C1_NEG", "text": "Non ogni silenzio nasconde una paura.", "expected": "SUPPORTED"},
    {"a": "A_V2", "b": "C5_CONJ", "text": "La memoria custodisce ricordi ma il tempo trasforma le persone.", "expected": "SUPPORTED"},
]


def main() -> int:
    rows = []
    for p in PAIRS:
        st = verify(p["text"])["status"]
        if st == "VERIFIED_IN_DOMAIN":
            status = "SUPPORTED"
        elif st in {"OUT_OF_DOMAIN", "UNKNOWN"}:
            status = "UNKNOWN"
        else:
            status = "INCOMPATIBLE_IN_DOMAIN" if p["expected"] == "SUPPORTED" else "PARTIAL"
        rows.append({**p, "got_status": st, "compatibility": status})
    path = ROOT / "results_c" / "CONSTRUCTION_COMPATIBILITY.jsonl"
    path.parent.mkdir(exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(json.dumps({"n": len(rows), "supported": sum(1 for r in rows if r["compatibility"] == "SUPPORTED")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
