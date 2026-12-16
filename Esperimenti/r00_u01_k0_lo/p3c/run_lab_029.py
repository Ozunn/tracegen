"""Pipeline laboratorio Prompt 029."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
P3C = ROOT / "p3c"
OUT = P3C / "results"
PY = REPO / ".venv_tracegen" / "Scripts" / "python.exe"
if not PY.exists():
    PY = Path(sys.executable)


def run(script: str) -> dict:
    p = P3C / script
    r = subprocess.run([str(PY), str(p)], cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")
    return {
        "script": script,
        "code": r.returncode,
        "stdout_tail": (r.stdout or "")[-500:],
        "stderr_tail": (r.stderr or "")[-300:],
    }


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    steps = [
        "audit_gate028_029.py",
        "import_original_pilot_029.py",
        "thoughts_editorial_029.py",
        "profiles_matrix_029.py",
        "policy_engine_029.py",
        "reproduce_gpt_d40_029.py",
        "cpsat_book_029.py",
        "scale_analysis_029.py",
        "alter_tests_029.py",
        "test_p3c_catalog_029.py",
        "verify_independent_029.py",
    ]
    rows = [run(s) for s in steps]
    report = {
        "steps": rows,
        "all_zero": all(x["code"] == 0 for x in rows),
        "LOCK": False,
        "EDITORIALLY_APPROVED": False,
        "P3_UNIVERSAL": "SUSPENDED",
        "PLAN_B": "NOT_ACTIVATED",
    }
    (OUT / "RUN_LAB_029.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"all_zero": report["all_zero"], "n": len(rows)}, indent=2))
    return 0 if report["all_zero"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
