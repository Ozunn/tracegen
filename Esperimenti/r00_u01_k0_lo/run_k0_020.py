"""Runner PROMPT 020 — capacita + catalogo + scale."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run(mod: str) -> dict:
    p = subprocess.run([sys.executable, str(ROOT / mod)], cwd=str(ROOT), capture_output=True, text=True)
    return {"mod": mod, "rc": p.returncode, "out": (p.stdout or "")[-900:], "err": (p.stderr or "")[-400:]}


def main() -> int:
    steps = [
        "mcheck/fix_019_metrics.py",
        "mcheck/capacity_bad_h.py",
        "mcheck/abstract_n4_019.py",
        "certificate/certifier_v6.py",
        "expansion/search_n4.py",
        "book/build_micro_book_expansion.py",
        "catalog/build_thought_catalog.py",
        "scale/book_scale_feasibility.py",
        "book/build_micro_book_scale.py",
        "mcheck/test_preflight_019.py",
    ]
    rows = []
    for s in steps:
        r = run(s)
        rows.append(r)
        print(s, "rc=", r["rc"])
        if r["rc"] != 0:
            print(r["out"])
            print(r["err"])

    met = json.loads((ROOT / "results" / "METRICS_019_FIXED.json").read_text(encoding="utf-8"))
    cap = json.loads((ROOT / "results" / "CAPACITY_THEOREMS_020.json").read_text(encoding="utf-8"))
    cat = json.loads((ROOT / "results" / "THOUGHT_CATALOG_SUMMARY.json").read_text(encoding="utf-8"))
    scale = json.loads((ROOT / "results" / "BOOK_SCALE_FEASIBILITY.json").read_text(encoding="utf-8"))
    report = {
        "version": "k0.6-scale-020",
        "prompt": "020",
        "steps": [{"mod": r["mod"], "rc": r["rc"]} for r in rows],
        "all_rc0": all(r["rc"] == 0 for r in rows),
        "metrics_019_ok": met.get("all_ok"),
        "M5_EXISTS": met["candidate"]["M5_EXISTS"],
        "M5_ALL": met["candidate"]["M5_ALL"],
        "M5_INEVITABLE": met["candidate"]["M5_INEVITABLE"],
        "multisets": met["multisets_frozen_019"],
        "compact_match": cap.get("compact_all_match"),
        "catalog": cat,
        "capacity_max_N": scale["current_language"]["max_N_with_M4_TRUE"],
        "gap_100x10": scale["distance_summary"]["min_book_occ_at_10pp"] - scale["current_language"]["max_N_with_M4_TRUE"],
        "LEVEL_B_FULL": False,
        "LOCK": False,
        "K1_official": False,
        "CLAIM": "CAPACITY_RESEARCH_PARTIAL",
    }
    (ROOT / "results" / "RUN_K0_020.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in (
        "all_rc0", "CLAIM", "metrics_019_ok", "M5_EXISTS", "M5_ALL", "capacity_max_N", "gap_100x10", "LOCK"
    )}, indent=2))
    return 0 if report["all_rc0"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
