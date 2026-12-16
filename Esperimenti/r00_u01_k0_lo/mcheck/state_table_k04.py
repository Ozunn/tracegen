"""Tabella stati K0.4: OPEN solo se esiste chiusura futura dimostrata."""
from __future__ import annotations

import json
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from compose.closed_k03 import closed_fn_for, set_db  # noqa: E402
from lexobj.loader_v3 import load_db  # noqa: E402
from mcheck.three_valued import FALSE, TRUE, UNKNOWN  # noqa: E402


def future_closure(seq, left, form_of, closed_fn, min_len=3) -> str:
    """TRUE se esiste chiusura; FALSE se impossibile; UNKNOWN se incerto."""
    q = deque([(list(seq), list(left))])
    seen = set()
    saw_unk = False
    while q:
        s, rem = q.popleft()
        key = (tuple(s), frozenset(rem))
        if key in seen:
            continue
        seen.add(key)
        forms = [form_of[i] for i in s]
        st = closed_fn(forms) if forms else FALSE
        if st == TRUE and len(forms) >= min_len:
            return TRUE
        if st == UNKNOWN:
            saw_unk = True
        for oid in rem:
            q.append((s + [oid], [x for x in rem if x != oid]))
    return UNKNOWN if saw_unk else FALSE


def build_table(occurrences: list[dict], closed_fn, min_len: int = 3) -> dict:
    form_of = {o["occ_id"]: o["form"] for o in occurrences}
    ids = [o["occ_id"] for o in occurrences]
    rows = {}

    def rec(seq, left):
        forms = [form_of[i] for i in seq]
        pred = closed_fn(forms) if forms else FALSE
        moves = [{"occ_id": oid, "form": form_of[oid]} for oid in sorted(left)]
        if pred == TRUE and len(forms) >= min_len:
            label = "CLOSED"
            no_post = len(moves) == 0
        else:
            fut = future_closure(seq, left, form_of, closed_fn, min_len)
            if fut == TRUE:
                label = "OPEN"
                no_post = False
            elif fut == UNKNOWN:
                label = "UNKNOWN"
                no_post = False
            else:
                label = "DEAD"
                no_post = True
        rows[tuple(seq)] = {
            "seq_ids": list(seq),
            "forms": forms,
            "closed_pred": pred,
            "label": label,
            "legal_moves": moves,  # mosse fisiche ancora disponibili
            "NO_POST_CLOSURE_MOVES": pred == TRUE and len(moves) == 0,
            "recoverable": label == "OPEN" or label == "CLOSED",
        }
        for oid in list(left):
            rec(seq + [oid], [x for x in left if x != oid])

    rec([], ids)
    states = list(rows.values())
    return {
        "n_states": len(states),
        "counts": {k: sum(1 for s in states if s["label"] == k) for k in ("OPEN", "CLOSED", "DEAD", "UNKNOWN")},
        "states": states,
    }


def fixture_abc() -> dict:
    """Unica chiusura ABC: B e AC devono essere DEAD."""
    occ = [{"occ_id": x, "form": x} for x in ("A", "B", "C")]

    def closed(forms):
        return TRUE if forms == ["A", "B", "C"] else FALSE

    return build_table(occ, closed)


def main() -> int:
    db = load_db()
    set_db(db)
    cfg = json.loads((ROOT / "book" / "config_k0.json").read_text(encoding="utf-8"))
    occ = [o for p in cfg["pages"] for o in p["occurrences"]]
    table = build_table(occ, closed_fn_for(db))
    fix = fixture_abc()
    fix_ok = all(
        next(s for s in fix["states"] if s["forms"] == list(f))["label"] == "DEAD"
        for f in (["B"], ["A", "C"])
    ) and next(s for s in fix["states"] if s["forms"] == [])["label"] == "OPEN"
    (ROOT / "results" / "STATE_TABLE_K0.json").write_text(json.dumps(table, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (ROOT / "results" / "STATE_TABLE_FIXTURE_ABC.json").write_text(json.dumps({"ok": fix_ok, "counts": fix["counts"], "sample": [s for s in fix["states"] if s["forms"] in ([], ["B"], ["A", "C"], ["A", "B", "C"])]}, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"n": table["n_states"], "counts": table["counts"], "fixture_abc_ok": fix_ok}, indent=2))
    return 0 if fix_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
