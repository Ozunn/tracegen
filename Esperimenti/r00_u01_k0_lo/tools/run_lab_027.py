"""Orchestratore Prompt 027: dual-run su output rigenerati."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
OUT = ROOT / "results"
PY = REPO / ".venv_tracegen" / "Scripts" / "python.exe"
if not PY.exists():
    PY = Path(sys.executable)

SCRIPTS = [
    ROOT / "mcheck" / "theorem_imp_adv_027.py",
    ROOT / "mcheck" / "book_global_m4.py",
    ROOT / "mcheck" / "cegis_inventory_027.py",
    ROOT / "mcheck" / "mdd_reduced_027.py",
    ROOT / "mcheck" / "ling_diagnosis_027.py",
    ROOT / "mcheck" / "solver_bench_027.py",
    ROOT / "architecture" / "relabel_026_027.py",
    ROOT / "architecture" / "book_global_lab_027.py",
]


def run_one(script: Path) -> dict:
    p = subprocess.run(
        [str(PY), str(script)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return {
        "script": script.name,
        "rc": p.returncode,
        "stdout_tail": (p.stdout or "")[-800:],
        "stderr_tail": (p.stderr or "")[-400:],
    }


def main() -> int:
    OUT.mkdir(exist_ok=True)
    a_rows = [run_one(s) for s in SCRIPTS]
    b_rows = [run_one(s) for s in SCRIPTS]
    keys = [
        "THEOREM_IMP_ADV_027.json",
        "BOOK_GLOBAL_M4_027.json",
        "CEGIS_INVENTORY_027.json",
        "MDD_REDUCED_027.json",
        "LING_DIAGNOSIS_027.json",
        "SOLVER_BENCH_027.json",
        "BOOK_GLOBAL_LAB_027.json",
    ]

    def snap() -> dict:
        out = {}
        for k in keys:
            p = OUT / k
            if p.exists():
                out[k] = json.loads(p.read_text(encoding="utf-8"))
        return out

    # dopo dual run i file sono dell'ultima esecuzione
    final = snap()
    match = {
        "book100_m4": (
            (final.get("BOOK_GLOBAL_M4_027.json") or {})
            .get("feasible_026_book100.json", {})
            .get("BOOK_M4_GLOBAL")
        ),
        "book200_m4": (
            (final.get("BOOK_GLOBAL_M4_027.json") or {})
            .get("feasible_026_book200.json", {})
            .get("BOOK_M4_GLOBAL")
        ),
        "cegis_cycles": (final.get("CEGIS_INVENTORY_027.json") or {}).get("real_refinement_cycles"),
        "solver_ok": (final.get("SOLVER_BENCH_027.json") or {}).get("all_python_correct"),
        "premises": (final.get("THEOREM_IMP_ADV_027.json") or {}).get("premises_hold"),
    }
    dual = {
        "run_a_rc": [r["rc"] for r in a_rows],
        "run_b_rc": [r["rc"] for r in b_rows],
        "scripts": [s.name for s in SCRIPTS],
        "match_stable_claims": match,
        "run_a": a_rows,
        "run_b": b_rows,
    }
    (OUT / "DUAL_RUN_027.json").write_text(json.dumps(dual, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"dual": match, "rc_a": dual["run_a_rc"], "rc_b": dual["run_b_rc"]}, indent=2))
    return 0 if all(r == 0 for r in dual["run_a_rc"] + dual["run_b_rc"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
