"""Runner PROMPT 023 — Desktop Research Studio."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]


def run(cmd: list[str], cwd: Path) -> dict:
    p = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True)
    return {"cmd": cmd, "rc": p.returncode, "out": (p.stdout or "")[-700:], "err": (p.stderr or "")[-400:]}


def main() -> int:
    py = REPO / ".venv_tracegen" / "Scripts" / "python.exe"
    if not py.exists():
        py = Path(sys.executable)
    steps = [
        ( [str(py), str(ROOT / "architecture/page_diversity_limits.py")], ROOT),
        ( [str(py), str(ROOT / "architecture/synthesize_diverse_pages.py")], ROOT),
        ( [str(py), str(ROOT / "catalog/attach_p1_evidence_022.py")], ROOT),
        ( [str(py), str(ROOT / "book_studio/compile_studio_bundle.py")], ROOT),
        ( [str(py), str(ROOT / "book_studio/test_studio_parity.py")], ROOT),
        ( [str(py), str(REPO / "app/tests/test_desktop_023.py")], REPO),
    ]
    rows = []
    for cmd, cwd in steps:
        r = run(cmd, cwd)
        rows.append({"cmd": " ".join(cmd[-1:]), "rc": r["rc"]})
        print(cmd[-1], "rc=", r["rc"])
        if r["rc"] != 0:
            print(r["out"])
            print(r["err"])
    desk = json.loads((ROOT / "results" / "TEST_DESKTOP_023.json").read_text(encoding="utf-8"))
    parity = json.loads((ROOT / "results" / "TEST_STUDIO_PARITY_023.json").read_text(encoding="utf-8"))
    report = {
        "version": "desktop-023",
        "all_rc0": all(r["rc"] == 0 for r in rows),
        "steps": rows,
        "desktop": desk,
        "parity": {"passed": parity.get("passed"), "n": parity.get("n"), "browser_automation": parity.get("browser_automation")},
        "EXE_READY": False,
        "LOCK": False,
        "K1_official": False,
        "R04": False,
        "CLAIM": "ARCHITECTURE_RESEARCH_PARTIAL",
        "DESKTOP_STUDIO": "RESEARCH_SHELL_READY",
    }
    (ROOT / "results" / "RUN_K0_023.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("all_rc0", "CLAIM", "DESKTOP_STUDIO", "EXE_READY", "LOCK")}, indent=2))
    return 0 if report["all_rc0"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
