"""Dual-run laboratorio 030 REV.B: stabilita contenuti chiave."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "p3c" / "results"
PY = Path(__file__).resolve().parents[3] / ".venv_tracegen" / "Scripts" / "python.exe"
KEYS = [
    "PREFLIGHT_ALL_START_030REVB.json",
    "RUN_LAB_030REVB.json",
    "JOINT_ALLSTART_030REVB.json",
    "TESTS_030REVB.json",
]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    runs = []
    for i in range(2):
        subprocess.run([str(PY), str(ROOT / "lexmath" / "run_lab_030revb.py")], cwd=str(ROOT), check=False)
        subprocess.run([str(PY), str(ROOT / "lexmath" / "joint_allstart_030revb.py")], cwd=str(ROOT), check=False)
        subprocess.run([str(PY), str(ROOT / "lexmath" / "tests_030revb.py")], cwd=str(ROOT), check=False)
        snap = {k: digest(OUT / k) if (OUT / k).exists() else None for k in KEYS}
        # content-stable fields (ignore elapsed)
        pre = json.loads((OUT / "PREFLIGHT_ALL_START_030REVB.json").read_text(encoding="utf-8"))
        lab = json.loads((OUT / "RUN_LAB_030REVB.json").read_text(encoding="utf-8"))
        joint = json.loads((OUT / "JOINT_ALLSTART_030REVB.json").read_text(encoding="utf-8"))
        tests = json.loads((OUT / "TESTS_030REVB.json").read_text(encoding="utf-8"))
        runs.append({
            "i": i,
            "file_sha": snap,
            "content": {
                "survivors": pre.get("survivors"),
                "match_gpt_zero": pre.get("match_gpt_zero"),
                "D": lab.get("D"),
                "primary_status": (joint.get("primary_target") or {}).get("status"),
                "tests_pass": tests.get("PASS"),
                "tests_fail": tests.get("FAIL"),
            },
        })
    c0, c1 = runs[0]["content"], runs[1]["content"]
    report = {
        "all_content_stable": c0 == c1,
        "runs": runs,
        "LOCK": False,
    }
    (OUT / "DUAL_RUN_030REVB.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"all_content_stable": report["all_content_stable"], "content": c0}, indent=2))
    return 0 if report["all_content_stable"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
