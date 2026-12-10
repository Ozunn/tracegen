"""Prefissi OPEN / CLOSED / DEAD / UNKNOWN con continuazioni nel libro."""
from __future__ import annotations

import json
from itertools import product
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

from g1_sequence import g1_check
from morph_it import load_index

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"


def classify_prefix(
    words: Sequence[str],
    idx,
    continuations: Sequence[Sequence[str]],
    max_extra: int = 3,
) -> dict:
    """CLOSED se G1 PASS; DEAD se nessuna continuazione legale; altrimenti OPEN/UNKNOWN."""
    cur = g1_check(words, idx)
    if cur.verdict == "PASS":
        # puo restare estendibile
        extensible = False
        for cont in continuations:
            for k in range(1, min(max_extra, len(cont)) + 1):
                r = g1_check(list(words) + list(cont[:k]), idx)
                if r.verdict == "PASS":
                    extensible = True
                    break
        return {
            "prefix": " ".join(words),
            "state": "CLOSED",
            "extensible": extensible,
            "g1": cur.verdict,
            "reason": cur.reason,
        }
    if cur.verdict == "UNKNOWN":
        return {"prefix": " ".join(words), "state": "UNKNOWN", "g1": "UNKNOWN", "reason": cur.reason}

    # FAIL: verificare se recuperabile
    found = None
    for cont in continuations:
        for k in range(1, min(max_extra, len(cont)) + 1):
            cand = list(words) + list(cont[:k])
            r = g1_check(cand, idx)
            if r.verdict == "PASS":
                found = " ".join(cand)
                break
        if found:
            break
    if found:
        return {
            "prefix": " ".join(words),
            "state": "OPEN",
            "witness_closure": found,
            "g1_now": cur.verdict,
            "reason_now": cur.reason,
        }
    return {
        "prefix": " ".join(words),
        "state": "DEAD",
        "g1_now": cur.verdict,
        "reason_now": cur.reason,
        "note": "nessuna continuazione legale nel dominio/continuazioni fornite",
    }


def main() -> None:
    idx = load_index()
    # Continuazioni tipiche da un micro-lessico
    conts = [
        ["tutto"],
        ["tutto", "per", "ritrovarci"],
        ["perdiamo", "tutto"],
        ["cura", "ferite"],
        ["insegna", "verita"],
        ["trova", "pace"],
        ["apre", "strade"],
        ["tempo", "cura", "ferite"],
    ]
    prefixes = [
        ["Talvolta"],
        ["Talvolta", "perdiamo"],
        ["Talvolta", "perdiamo", "tutto"],
        ["il", "ogni"],
        ["il", "ogni", "ferite"],
        ["il", "tempo"],
        ["il", "tempo", "cura"],
        ["chi", "cerca"],
        ["ogni", "giorno"],
    ]
    # normalizza minuscolo per morph
    rows = []
    for p in prefixes:
        rows.append(classify_prefix([w.casefold() for w in p], idx, conts))
    OUT.mkdir(exist_ok=True)
    (OUT / "prefixes.json").write_text(
        json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(rows, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
