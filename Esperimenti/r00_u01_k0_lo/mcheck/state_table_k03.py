"""Tabella stati K0.3: OPEN solo con continuazione legale dimostrata."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from compose.closed_k03 import closed_fn_for, set_db  # noqa: E402
from lexobj.loader_v3 import load_db  # noqa: E402
from mcheck.three_valued import FALSE, TRUE, UNKNOWN  # noqa: E402


def build_table(occurrences: list[dict], closed_fn) -> dict:
    form_of = {o["occ_id"]: o["form"] for o in occurrences}
    ids = [o["occ_id"] for o in occurrences]
    rows = {}

    def rec(seq, left):
        forms = [form_of[i] for i in seq]
        pred = closed_fn(forms) if forms else FALSE
        moves = [{"occ_id": oid, "form": form_of[oid]} for oid in sorted(left)]
        if pred == TRUE:
            label = "CLOSED"
            # non bloccare automaticamente: mosse residue restano legali se esistono
            post = moves
            no_post = len(moves) == 0
        elif pred == UNKNOWN:
            label = "UNKNOWN"
            post = moves
            no_post = False
        elif forms and not left:
            label = "DEAD"
            post = []
            no_post = True
        elif moves:
            label = "OPEN"
            post = moves
            no_post = False
        else:
            label = "DEAD"
            post = []
            no_post = True
        rows[tuple(seq)] = {
            "seq_ids": list(seq),
            "forms": forms,
            "closed_pred": pred,
            "label": label,
            "legal_moves": post,
            "NO_POST_CLOSURE_MOVES": pred == TRUE and no_post,
        }
        if pred == TRUE:
            # esplora comunque continuazioni residue per tabella completa
            for oid in list(left):
                rec(seq + [oid], [x for x in left if x != oid])
            return
        for oid in list(left):
            rec(seq + [oid], [x for x in left if x != oid])

    rec([], ids)
    states = list(rows.values())
    return {
        "n_states": len(states),
        "counts": {k: sum(1 for s in states if s["label"] == k) for k in ("OPEN", "CLOSED", "DEAD", "UNKNOWN")},
        "states": states,
    }


def main() -> int:
    db = load_db()
    set_db(db)
    cfg = json.loads((ROOT / "book" / "config_k0.json").read_text(encoding="utf-8"))
    occ = []
    for p in cfg["pages"]:
        occ.extend(p["occurrences"])
    table = build_table(occ, closed_fn_for(db))
    (ROOT / "results" / "STATE_TABLE_K0.json").write_text(json.dumps(table, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"n": table["n_states"], "counts": table["counts"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
