"""Orchestratore Prompt 028 REV.B — dual run."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
OUT = ROOT / "p3c" / "results"
PY = REPO / ".venv_tracegen" / "Scripts" / "python.exe"
if not PY.exists():
    PY = Path(sys.executable)

SCRIPTS = [
    ROOT / "p3c" / "morphit_sqlite_028.py",
    ROOT / "p3c" / "pilot_rebuild_028.py",
    ROOT / "p3c" / "thoughts_corpus_028.py",
    ROOT / "p3c" / "policy_engine_028.py",
    ROOT / "p3c" / "candidates_028.py",
    ROOT / "p3c" / "matrix_p3c_028.py",
    ROOT / "p3c" / "cpsat_book_028.py",
    ROOT / "p3c" / "verify_p3c_028.py",
    ROOT / "p3c" / "alter_tests_028.py",
    ROOT / "p3c" / "build_registry_028.py",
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
    return {"script": script.name, "rc": p.returncode, "tail": (p.stdout or "")[-600:], "err": (p.stderr or "")[-400:]}


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    a = [run_one(s) for s in SCRIPTS]
    b = [run_one(s) for s in SCRIPTS]
    dual = {
        "run_a_rc": [x["rc"] for x in a],
        "run_b_rc": [x["rc"] for x in b],
        "run_a": a,
        "run_b": b,
        "stable": {
            "morph": (OUT.parent / "data" / "MORPHIT_MANIFEST.json").exists(),
            "policy": json.loads((OUT / "POLICY_TESTS_028.json").read_text(encoding="utf-8")).get("POLICY_FORMAL_PASS") if (OUT / "POLICY_TESTS_028.json").exists() else None,
            "cpsat": json.loads((OUT / "CPSAT_RUNS_028.json").read_text(encoding="utf-8")).get("best", {}).get("status") if (OUT / "CPSAT_RUNS_028.json").exists() else None,
        },
    }
    (OUT / "DUAL_RUN_028.json").write_text(json.dumps(dual, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"rc_a": dual["run_a_rc"], "rc_b": dual["run_b_rc"], "stable": dual["stable"]}, indent=2))
    return 0 if all(r == 0 for r in dual["run_a_rc"] + dual["run_b_rc"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
