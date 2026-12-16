"""Parita UI/motore: ogni stato della tabella confrontato col predicato closed."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from compose.closed_k02 import closed_fn  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402


def main() -> int:
    table = json.loads((ROOT / "results" / "STATE_TABLE_K0.json").read_text(encoding="utf-8"))
    mismatches = []
    for s in table["states"]:
        pred = closed_fn(s["forms"]) if s["forms"] else "FALSE"
        if s["forms"] and pred != s["closed_pred"]:
            mismatches.append({"forms": s["forms"], "table": s["closed_pred"], "engine": pred})
        # label consistency
        if pred == TRUE and s["label"] != "CLOSED":
            mismatches.append({"forms": s["forms"], "issue": "TRUE_not_CLOSED", "label": s["label"]})
        if s["label"] == "CLOSED" and pred != TRUE:
            mismatches.append({"forms": s["forms"], "issue": "CLOSED_not_TRUE", "pred": pred})
        if s["label"] == "CLOSED" and s["legal_moves"]:
            mismatches.append({"forms": s["forms"], "issue": "CLOSED_with_moves"})
    report = {
        "n_states": table["n_states"],
        "mismatches": mismatches,
        "parity_ok": len(mismatches) == 0,
        "counts": table["counts"],
    }
    (ROOT / "results" / "PARITY_UI_ENGINE.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"parity_ok": report["parity_ok"], "n": report["n_states"], "mismatches": len(mismatches)}, indent=2))
    return 0 if report["parity_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
