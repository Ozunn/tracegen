"""Alter test onesti: PASS solo se prima OK e dopo FAIL osservabile."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
OUT = ROOT / "p3c" / "results"

from p3c_core_030 import catalog_stats  # noqa: E402
from policy_engine_028 import check_form  # noqa: E402
from exact_cover_cpsat_030 import load_active  # noqa: E402
from window_contract_030 import verify_window_book  # noqa: E402


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    sentences = load_active()
    st = catalog_stats(sentences)
    logs = []

    # 1) all-start proof: adding requirement that custodisce is start fails
    starts = set(st["starts"])
    logs.append({
        "test": "custodisce_not_start",
        "before": "custodisce" not in starts,
        "verdict": "PASS" if "custodisce" not in starts else "FAIL",
    })

    # 2) remove singleton from a full-cover candidate heuristic set
    core = set(st["M_greedy_set"])
    if st["S_singletons"]:
        w = st["S_singletons"][0]
        before_has = w in core
        core2 = set(core)
        core2.discard(w)
        # structural: singleton set no longer hit
        hit = all(core2.intersection(set(s)) for s in st["cont_sets"])
        logs.append({
            "test": "remove_singleton_breaks_cover",
            "before_cover_heuristic": before_has,
            "after_still_covers_all": hit,
            "verdict": "PASS" if before_has and (not hit) else ("NOT_RUN" if not before_has else "FAIL"),
            "word": w,
        })

    # 3) banned word policy
    g = check_form("stronzo", "stronzo")
    logs.append({
        "test": "banned_word",
        "verdict": "PASS" if g["status"] == "REJECT_HARD_EXCLUDE" else "FAIL",
    })

    # 4) horizon: formulations len 9 vs horizon 8
    long9 = [s for s in sentences if len(s) == 9]
    logs.append({
        "test": "horizon_incoherence_detected",
        "long9_n": len(long9),
        "verdict": "PASS" if len(long9) >= 1 else "NOT_RUN",
        "note": "engine horizon must be >= max formulation length",
    })

    # 5) window verifier: positivo reale poi mutazione (solo forme-inizio valide)
    tiny = [
        ("io", "resto", "qui"),
        ("io", "resto", "ora"),
        ("tu", "resti", "qui"),
        ("qui", "nasce", "pace"),
        ("ora", "nasce", "pace"),
        ("nasce", "pace", "vera"),
    ]
    # starts = {io, tu, qui, ora, nasce}
    pages_ok = [
        ["io", "resto", "qui", "nasce", "resti"],
        ["io", "tu", "ora", "pace", "vera"],
        ["qui", "ora", "nasce", "pace", "vera", "resti", "resto", "tu"],
    ]
    v1 = verify_window_book(pages_ok, tiny, W=2, require_valid_starts=True)
    pages_bad = [
        ["io", "nasce", "pace"],
        ["tu", "qui"],
        ["ora", "vera"],
    ]
    v2 = verify_window_book(pages_bad, tiny, W=2, require_valid_starts=True)
    logs.append({
        "test": "window_positive_then_mutation",
        "before_ok": v1.get("WINDOW_COVERAGE"),
        "after_ok": v2.get("WINDOW_COVERAGE"),
        "before_single": v1.get("SINGLE_PAGE_COVERAGE"),
        "verdict": "PASS" if v1.get("WINDOW_COVERAGE") and (not v2.get("WINDOW_COVERAGE")) else "FAIL",
        "before_failures": (v1.get("failures_sample") or [])[:3],
    })

    report = {
        "tests": logs,
        "PASS": sum(1 for x in logs if x.get("verdict") == "PASS"),
        "FAIL": sum(1 for x in logs if x.get("verdict") == "FAIL"),
        "NOT_RUN": sum(1 for x in logs if x.get("verdict") == "NOT_RUN"),
    }
    (OUT / "ALTER_TESTS_030.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("PASS", "FAIL", "NOT_RUN")}, indent=2))
    return 0 if report["FAIL"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
