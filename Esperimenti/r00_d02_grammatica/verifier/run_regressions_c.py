"""Regressioni D02-C (etichette solo nei test)."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("TRACEGEN_PROFILE", "REVIEW_FIXTURE")
os.environ.setdefault("TRACEGEN_MORPHIT_PATH", str(ROOT / "fixtures" / "morph_it_mini.txt"))

# reset morph cache
import portable.morph_bridge as mb

mb._INDEX = None

from verifier.g1_engine_c import verify

CASES = [
    ("Il tempo cura le ferite.", "VERIFIED_IN_DOMAIN"),
    ("Il tempo cura ogni ferita.", "VERIFIED_IN_DOMAIN"),
    ("La memoria curiamo ricordi", "REJECTED_IN_DOMAIN"),
    ("Lo tempo cura le ferite.", "REJECTED_IN_DOMAIN"),
    ("Gli sogni aprono strade.", "REJECTED_IN_DOMAIN"),
    ("Lo silenzio cambia.", "REJECTED_IN_DOMAIN"),
    # Registro Tracegen: elisione femminile facoltativa (Crusca); la+vocale ammessa.
    ("La anima cambia.", "VERIFIED_IN_DOMAIN"),
    ("Il tempo cura @ le ferite.", "REJECTED_IN_DOMAIN"),
    ("Il tempo cura # le ferite.", "REJECTED_IN_DOMAIN"),
    ("Il tempo. Cura le ferite.", "REJECTED_IN_DOMAIN"),
    ("Il tempo! cura le ferite.", "REJECTED_IN_DOMAIN"),
    ("Non tutto cambia.", "VERIFIED_IN_DOMAIN"),
    ("Il dubbio è fragile.", "VERIFIED_IN_DOMAIN"),
    ("La quiete nasce nel silenzio.", "VERIFIED_IN_DOMAIN"),
    ("Possiamo ascoltare.", "VERIFIED_IN_DOMAIN"),
    ("Il tempo cambia le strade.", "VERIFIED_IN_DOMAIN"),
    ("Il tempo cambia.", "VERIFIED_IN_DOMAIN"),
]


def main() -> int:
    rows = []
    tp = tn = fp = fn = other = 0
    for text, exp in CASES:
        r = verify(text)
        got = r["status"]
        rows.append({"text": text, "expected": exp, "got": got, "reason": r.get("reason")})
        if exp == "VERIFIED_IN_DOMAIN" and got == "VERIFIED_IN_DOMAIN":
            tp += 1
        elif exp == "REJECTED_IN_DOMAIN" and got == "REJECTED_IN_DOMAIN":
            tn += 1
        elif exp == "REJECTED_IN_DOMAIN" and got == "VERIFIED_IN_DOMAIN":
            fp += 1
        elif exp == "VERIFIED_IN_DOMAIN" and got == "REJECTED_IN_DOMAIN":
            fn += 1
        else:
            other += 1
    report = {"tp": tp, "tn": tn, "fp": fp, "fn": fn, "other": other, "n": len(rows), "rows": rows}
    out = ROOT / "results_c"
    out.mkdir(exist_ok=True)
    (out / "G1C_REGRESSION.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("n", "tp", "tn", "fp", "fn", "other")}, indent=2))
    for row in rows:
        if row["expected"] != row["got"]:
            print("MISMATCH", row["expected"], "->", row["got"], row["text"], row.get("reason"))
    return 0 if fp == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
