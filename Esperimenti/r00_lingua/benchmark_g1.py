"""Benchmark indipendente G1 (held-out + controesempi supervisore)."""
from __future__ import annotations

import json
from pathlib import Path

from g1_sequence import g1_check, g1_to_dict
from morph_it import load_index

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"

# Etichette motivate da regole grammaticali documentate, NON dal verificatore.
CASES = [
    # Controesempi GPT (obbligatori)
    {"id": "CE1", "text": "il ogni tempo cura", "gold": "FAIL", "why": "due determinanti incompatibili"},
    {"id": "CE2", "text": "il ogni silenzio insegna", "gold": "FAIL", "why": "due determinanti incompatibili"},
    {"id": "CE3", "text": "il ogni ferite cura", "gold": "FAIL", "why": "DET incompatibili / accordo"},
    {"id": "CE4", "text": "il tempo cura ogni", "gold": "FAIL", "why": "determinante finale senza nome"},
    {"id": "CE5", "text": "il tempo cura insegna", "gold": "FAIL", "why": "due verbi finiti adiacenti"},
    # Corrette (dominio ristretto)
    {"id": "OK1", "text": "il tempo cura ferite", "gold": "PASS", "why": "DET NOUN VER NOUN"},
    {"id": "OK2", "text": "ogni giorno conta", "gold": "PASS", "why": "DET NOUN VER"},
    {"id": "OK3", "text": "chi cerca trova", "gold": "PASS", "why": "PRO VER VER proverbiale"},
    {"id": "OK4", "text": "il silenzio insegna verita", "gold": "PASS", "why": "DET NOUN VER NOUN"},
    {"id": "OK5", "text": "la pazienza vince tutto", "gold": "PASS", "why": "DET NOUN VER NOUN"},
    # Incomplete / errate
    {"id": "BAD1", "text": "il tempo", "gold": "FAIL", "why": "clausola incompleta"},
    {"id": "BAD2", "text": "cura insegna tempo", "gold": "FAIL", "why": "ordine/verbi"},
    {"id": "BAD3", "text": "le tempo cura ferite", "gold": "FAIL", "why": "accordo DET-NOUN"},
    # Held-out (non usati per tarare regole ad hoc oltre il dominio)
    {"id": "HO1", "text": "ogni male insegna qualcosa", "gold": "PASS", "why": "DET NOUN VER NOUN"},
    {"id": "HO2", "text": "chi tace acconsente", "gold": "PASS", "why": "PRO VER VER"},
    {"id": "HO3", "text": "il coraggio apre strade", "gold": "PASS", "why": "DET NOUN VER NOUN"},
]


def main() -> None:
    idx = load_index()
    rows = []
    tp = tn = fp = fn = unk = 0
    for c in CASES:
        r = g1_check(c["text"].split(), idx)
        pred = r.verdict
        gold = c["gold"]
        if pred == "UNKNOWN":
            unk += 1
            outcome = "UNKNOWN"
        elif gold == "PASS" and pred == "PASS":
            tp += 1
            outcome = "TP"
        elif gold == "FAIL" and pred == "FAIL":
            tn += 1
            outcome = "TN"
        elif gold == "FAIL" and pred == "PASS":
            fp += 1
            outcome = "FP"
        else:
            fn += 1
            outcome = "FN"
        rows.append({**c, "pred": pred, "outcome": outcome, "detail": g1_to_dict(r)})
    summary = {
        "n": len(CASES),
        "TP": tp,
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "UNKNOWN": unk,
        "ce_gpt_ok": all(
            x["outcome"] == "TN" for x in rows if x["id"].startswith("CE")
        ),
        "rows": rows,
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "benchmark_g1.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({k: summary[k] for k in ("n", "TP", "TN", "FP", "FN", "UNKNOWN", "ce_gpt_ok")}, indent=2))


if __name__ == "__main__":
    main()
