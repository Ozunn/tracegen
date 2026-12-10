"""Entry point G1 D02-B — nessun pattern su frasi del benchmark."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from verifier.g1_engine import verify  # noqa: E402


# Etichette attese solo nei TEST (non nel motore)
HISTORICAL_AND_SUPERVISOR = [
    ("il ogni tempo cura", "FAIL"),
    ("il ogni silenzio insegna", "FAIL"),
    ("il ogni ferite cura", "FAIL"),
    ("il tempo cura ogni", "FAIL"),
    # ambigua: insegna puo' essere NOUN oggetto -> PASS in Level A (documentato)
    ("il tempo cura insegna", "PASS"),
    ("il tempo curiamo ferite", "FAIL"),
    ("i sogni cura ferite", "FAIL"),
    ("il tempo silenzio", "FAIL"),
    ("la un", "FAIL"),
    ("Il tempo cura le ferite.", "PASS"),
    ("La memoria custodisce ricordi.", "PASS"),
    ("I sogni aprono nuove strade.", "PASS"),
    ("Il memoria custodisce ricordi.", "FAIL"),
    ("I sogni apre nuove strade.", "FAIL"),
    # controesempi supervisione GPT
    ("La memoria curiamo ricordi", "FAIL"),
    ("Le strade nasce", "FAIL"),
    ("Il silenzio cura cura ferite", "FAIL"),
    ("Il tempo cura xyz", "OUT_OF_DOMAIN"),
    ("Il tempo cura le ferite le", "FAIL"),
    ("Il tempo cura le ferite e", "FAIL"),
    ("Il tempo cambia cambia", "FAIL"),
    ("Il tempo cura ogni ferita", "PASS"),
]


def _norm_status(s: str) -> str:
    if s == "OUT_OF_DOMAIN":
        return "OUT_OF_DOMAIN"
    return s


def main() -> int:
    rows = []
    tp = tn = fp = fn = unk = ood = 0
    for text, expected in HISTORICAL_AND_SUPERVISOR:
        r = verify(text)
        got = _norm_status(r["status"])
        rows.append({"text": text, "expected": expected, "got": got, "detail": r})
        if got == "UNKNOWN":
            unk += 1
        elif got == "OUT_OF_DOMAIN":
            if expected in {"OUT_OF_DOMAIN", "UNKNOWN"}:
                ood += 1
            elif expected == "FAIL":
                # OOD su negativo noto: non FP
                ood += 1
            else:
                fn += 1
        elif expected == "PASS" and got == "PASS":
            tp += 1
        elif expected == "FAIL" and got == "FAIL":
            tn += 1
        elif expected == "PASS" and got == "FAIL":
            fn += 1
        elif expected == "FAIL" and got == "PASS":
            fp += 1
        elif expected == "OUT_OF_DOMAIN" and got == "OUT_OF_DOMAIN":
            ood += 1
        else:
            unk += 1
    report = {
        "n": len(rows),
        "tp": tp,
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "unknown": unk,
        "ood": ood,
        "g1_invalidated_blacklist": True,
        "engine": "FeatureEarleyChartParser+Morph-it",
        "rows": rows,
    }
    out = ROOT / "results_b" / "G1B_REGRESSION.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    summary = {k: report[k] for k in ("n", "tp", "tn", "fp", "fn", "unknown", "ood")}
    print(json.dumps(summary, indent=2))
    fps = [x for x in rows if x["expected"] == "FAIL" and x["got"] == "PASS"]
    if fps:
        print("FALSE_POSITIVES:")
        for x in fps:
            print(" ", x["text"])
    return 0 if fp == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
