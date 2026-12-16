"""Test verificatore compatto: ternario + pesi frontiera vs N!."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mcheck.compact_verifier import verify_m4_compact  # noqa: E402
from mcheck.three_valued import FALSE, TRUE, UNKNOWN  # noqa: E402


def occ_forms(*fs):
    return list(fs)


def main() -> int:
    rows = []

    def closed_u3f4(forms):
        if len(forms) == 3:
            return UNKNOWN
        if len(forms) == 4:
            return FALSE
        return FALSE

    r = verify_m4_compact(occ_forms("A", "B", "C", "D"), closed_u3f4, 3)
    rows.append({"id": "M4_UNKNOWN_not_FALSE", "ok": r["M4_status"] == "M4_UNKNOWN", "got": r["M4_status"]})

    def closed_len3(forms):
        return TRUE if len(forms) >= 3 else FALSE

    r2 = verify_m4_compact(occ_forms("A", "B", "C", "D", "E"), closed_len3, 3)
    # frontier weight 60; complete paths 120 = 60 * 2!
    rows.append({
        "id": "frontier_vs_complete",
        "ok": r2["first_closure_frontier_weight"] == 60 and r2["complete_paths_covered_estimate"] == 120,
        "frontier": r2["first_closure_frontier_weight"],
        "complete": r2["complete_paths_covered_estimate"],
        "nfact": math.factorial(5),
    })

    from expansion.closed_imp import closed_imp
    r3 = verify_m4_compact(["respira", "qui", "ora", "piano"], closed_imp, 3)
    rows.append({"id": "probe_M4_TRUE", "ok": r3["M4_status"] == "M4_TRUE", "B": r3.get("B")})

    report = {"passed": sum(1 for x in rows if x["ok"]), "n": len(rows), "rows": rows}
    (ROOT / "results" / "TEST_COMPACT_021.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"passed": report["passed"], "n": report["n"]}, indent=2))
    for x in rows:
        if not x["ok"]:
            print("FAIL", x)
    return 0 if report["passed"] == report["n"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
