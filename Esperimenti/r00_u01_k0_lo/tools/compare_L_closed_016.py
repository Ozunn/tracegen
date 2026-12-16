"""Confronto L compilato vs predicato CLOSED."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from compose.closed_k03 import closed_fn_for, set_db  # noqa: E402
from compose.engine_k03 import compile_L  # noqa: E402
from lexobj.loader_v3 import load_db  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402


def main() -> int:
    db = load_db()
    set_db(db)
    fn = closed_fn_for(db)
    L = compile_L(db)
    false_pos, false_neg = [], []
    for s in L["L_CLOSED"]:
        if fn(s.split()) != TRUE:
            false_pos.append(s)
    for s in L["L_CANDIDATE"]:
        if fn(s.split()) == TRUE and s not in L["L_CLOSED"]:
            false_neg.append(s)
    report = {
        "n_candidate": L["n_candidate"],
        "n_closed": L["n_closed"],
        "n_unknown": len(L["L_UNKNOWN"]),
        "false_positives": false_pos,
        "false_negatives": false_neg,
        "ok": not false_pos and not false_neg,
        "FIRST": L["FIRST"],
    }
    (ROOT / "results" / "L_CLOSED_COMPARE.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (ROOT / "results" / "LANGUAGE_K0.json").write_text(json.dumps(L, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"ok": report["ok"], "n_closed": report["n_closed"], "fp": len(false_pos), "fn": len(false_neg)}, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
