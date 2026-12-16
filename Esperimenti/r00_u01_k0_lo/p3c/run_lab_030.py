"""Pipeline laboratorio Prompt 030."""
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
    r = subprocess.run([str(PY), str(P3C / script)], cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")
    return {"script": script, "code": r.returncode, "stdout_tail": (r.stdout or "")[-400:], "stderr_tail": (r.stderr or "")[-200:]}


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    steps = [
        "audit_gate029_030.py",
        "allstart_proof_030.py",
        "exact_cover_cpsat_030.py",
        "import_window_probe_030.py",
        "families_editorial_030.py",
        "profiles_operative_030.py",
        "policy_path_030.py",
        "window_contract_030.py",
        "register_books_030.py",
        "compare_profiles_030.py",
        "alter_tests_030.py",
        "verify_independent_030.py",
    ]
    rows = [run(s) for s in steps]
    # import may return 2 if ZIP missing — non blocca il mandato ma segnala
    critical = [x for x in rows if x["script"] != "import_window_probe_030.py" and x["code"] != 0]
    report = {
        "steps": rows,
        "critical_ok": len(critical) == 0,
        "zip_import_code": next((x["code"] for x in rows if x["script"].startswith("import_")), None),
        "LOCK": False,
        "EDITORIALLY_APPROVED": False,
        "P3_UNIVERSAL": "SUSPENDED",
        "PLAN_B": "NOT_ACTIVATED",
    }
    (OUT / "RUN_LAB_030.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"critical_ok": report["critical_ok"], "zip": report["zip_import_code"], "n": len(rows)}, indent=2))
    return 0 if report["critical_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
