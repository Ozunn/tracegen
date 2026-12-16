"""Tabella completa stati/mosse K0 (dominio piccolo)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from compose.closed_k02 import closed_fn  # noqa: E402
from mcheck.three_valued import FALSE, TRUE, UNKNOWN  # noqa: E402


def label_state(forms: list[str], remaining: list[str], closed_status: str) -> str:
    if closed_status == TRUE:
        return "CLOSED"
    if closed_status == UNKNOWN:
        return "UNKNOWN"
    if not remaining and forms:
        return "DEAD"
    return "OPEN"


def build_table(occurrences: list[dict]) -> dict:
    form_of = {o["occ_id"]: o["form"] for o in occurrences}
    ids = [o["occ_id"] for o in occurrences]
    states = []

    def rec(seq: list[str], left: list[str]):
        forms = [form_of[i] for i in seq]
        st = closed_fn(forms) if forms else FALSE
        # empty prefix: not closed
        if not forms:
            st = FALSE
        lab = label_state(forms, left, st)
        moves = []
        if lab not in {"CLOSED", "DEAD"}:
            for oid in sorted(left):
                moves.append({"occ_id": oid, "form": form_of[oid]})
        states.append({
            "seq_ids": list(seq),
            "forms": forms,
            "remaining": [form_of[i] for i in left],
            "closed_pred": st,
            "label": lab,
            "legal_moves": moves,
            "NO_POST_CLOSURE_MOVES": lab == "CLOSED" and len(moves) == 0,
        })
        if lab == "CLOSED":
            return
        for oid in list(left):
            nleft = [x for x in left if x != oid]
            rec(seq + [oid], nleft)

    rec([], ids)
    # dedupe by seq_ids key
    uniq = {}
    for s in states:
        key = tuple(s["seq_ids"])
        uniq[key] = s
    rows = list(uniq.values())
    return {
        "n_states": len(rows),
        "counts": {
            "OPEN": sum(1 for r in rows if r["label"] == "OPEN"),
            "CLOSED": sum(1 for r in rows if r["label"] == "CLOSED"),
            "DEAD": sum(1 for r in rows if r["label"] == "DEAD"),
            "UNKNOWN": sum(1 for r in rows if r["label"] == "UNKNOWN"),
        },
        "states": rows,
    }


def main() -> int:
    cfg = json.loads((ROOT / "book" / "config_k0.json").read_text(encoding="utf-8"))
    occ = []
    for p in cfg["pages"]:
        occ.extend(p["occurrences"])
    table = build_table(occ)
    out = ROOT / "results" / "STATE_TABLE_K0.json"
    out.write_text(json.dumps(table, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"n_states": table["n_states"], "counts": table["counts"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
