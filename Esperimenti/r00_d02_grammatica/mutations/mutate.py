"""Mutatori grammaticali deterministici + metamorfici."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from verifier.g1_engine import verify

# Precondizioni etichette: non derivate dal verificatore sotto test
CASES = [
    {
        "id": "M01",
        "base": "Il tempo cura le ferite",
        "mutated": "I tempi cura le ferite",
        "mutation": "SUBJ_NUM_WITHOUT_VERB",
        "expected": "FAIL",
        "class": "VIOLATION",
    },
    {
        "id": "M02",
        "base": "Il tempo cura le ferite",
        "mutated": "I tempi curano le ferite",
        "mutation": "SUBJ_AND_VERB_PL",
        "expected": "PASS",
        "class": "VALID_TRANSFORM",
    },
    {
        "id": "M03",
        "base": "La memoria custodisce ricordi",
        "mutated": "Il memoria custodisce ricordi",
        "mutation": "DET_GENDER",
        "expected": "FAIL",
        "class": "VIOLATION",
    },
    {
        "id": "M04",
        "base": "La memoria custodisce ricordi",
        "mutated": "Le memorie custodiscono ricordi",
        "mutation": "SUBJ_PL_METAMORPHIC",
        "expected": "PASS",
        "class": "VALID_TRANSFORM",
    },
    {
        "id": "M05",
        "base": "Il tempo cura le ferite",
        "mutated": "Il tempo curiamo le ferite",
        "mutation": "VERB_PERSON",
        "expected": "FAIL",
        "class": "VIOLATION",
    },
    {
        "id": "M06",
        "base": "Il tempo cura le ferite",
        "mutated": "Il tempo cura",
        "mutation": "DROP_OBJ_V2",
        "expected": "FAIL",
        "class": "VIOLATION",
    },
    {
        "id": "M07",
        "base": "Il tempo cura le ferite",
        "mutated": "Il tempo cura le ferite e",
        "mutation": "TRAILING_CONJ",
        "expected": "FAIL",
        "class": "VIOLATION",
    },
    {
        "id": "M08",
        "base": "Il tempo cura le ferite",
        "mutated": "Il tempo cura le ferite xyz",
        "mutation": "FOREIGN_TOKEN",
        "expected": "OUT_OF_DOMAIN",
        "class": "OUT_OF_DOMAIN",
    },
    {
        "id": "M09",
        "base": "Il silenzio cambia",
        "mutated": "Il silenzio cambia cambia",
        "mutation": "DUP_VERB",
        "expected": "FAIL",
        "class": "VIOLATION",
    },
    {
        "id": "M10",
        "base": "I sogni aprono nuove strade",
        "mutated": "I sogni apre nuove strade",
        "mutation": "VERB_NUM",
        "expected": "FAIL",
        "class": "VIOLATION",
    },
    {
        "id": "M11",
        "base": "Il tempo cura ogni ferita",
        "mutated": "Il tempo cura ogni ferita",
        "mutation": "IDENTITY",
        "expected": "PASS",
        "class": "VALID_TRANSFORM",
    },
    {
        "id": "M12",
        "base": "La distanza nasce",
        "mutated": "Le distanze nascono",
        "mutation": "METAMORPHIC_PL",
        "expected": "PASS",
        "class": "VALID_TRANSFORM",
    },
]


def main() -> int:
    rows = []
    for c in CASES:
        b = verify(c["base"])
        m = verify(c["mutated"])
        ok = m["status"] == c["expected"]
        rows.append(
            {
                **c,
                "base_status": b["status"],
                "mut_status": m["status"],
                "match_expected": ok,
            }
        )
    by_class = {}
    for r in rows:
        by_class.setdefault(r["class"], {"n": 0, "ok": 0})
        by_class[r["class"]]["n"] += 1
        by_class[r["class"]]["ok"] += int(r["match_expected"])
    report = {
        "n": len(rows),
        "ok": sum(1 for r in rows if r["match_expected"]),
        "by_class": by_class,
        "rows": rows,
        "label_source": "precondizioni manuali versionate; non etichette da G1",
    }
    out = ROOT / "results_b"
    out.mkdir(exist_ok=True)
    (out / "MUTATIONS.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"n": report["n"], "ok": report["ok"], "by_class": by_class}, indent=2))
    return 0 if report["ok"] == report["n"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
