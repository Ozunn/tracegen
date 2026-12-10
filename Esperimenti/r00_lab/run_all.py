"""Esegue lab e ASSERISCE le proprieta dichiarate (non solo exit 0)."""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = ROOT / "venv" / "Scripts" / "python.exe"
OUT = ROOT / "results"


def assert_props(report: dict) -> list:
    fails = []
    if not report["exp_1944"]["assert_ok"]:
        fails.append("1944 counts")
    if report["exp_1944"]["counts"].get("3") != 972:
        fails.append("1944 count3")
    if report["exp_1944"]["counts"].get("4") != 972:
        fails.append("1944 count4")
    if not report["exp_dfa"]["all_match"]:
        fails.append("dfa_rule_mismatch")
    if not report["exp_z3_inevitable"]["pass"]:
        fails.append("z3_inevitable")
    if report["exp_z3_agreement"]["wrong_rule_allows_object_diff"] != "unsat":
        fails.append("z3_object_agreement_trap")
    if not report["exp_anti_tautology"]["pass"]:
        fails.append("anti_tautology")
    if not report["exp_negatives"]["all_expected"]:
        fails.append("negatives_reason")
    # Proprieta rivisitazione: adversarial deve poter ritardare rispetto a 3
    adv = report["exp_revisit"]["adversarial_trap_circular"]
    if adv["first_closure"] is not None and adv["first_closure"] < 3:
        fails.append("closure_before_min")
    # Anchors: B prematuro
    if not report["exp_anchors"]["E03_premature"]["violates_min_editorial"]:
        fails.append("anchor_B")
    return fails


def main() -> int:
    OUT.mkdir(exist_ok=True)
    exe = str(PY if PY.exists() else sys.executable)
    t0 = time.perf_counter()
    proc = subprocess.run([exe, str(ROOT / "exp_core.py")], cwd=str(ROOT),
                          capture_output=True, text=True, encoding="utf-8")
    elapsed = round(time.perf_counter() - t0, 3)
    if proc.returncode != 0:
        summary = {
            "ok": False,
            "reason": "exp_core_crashed",
            "stderr": proc.stderr[-4000:],
            "seconds": elapsed,
        }
        (OUT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
        print(json.dumps(summary, indent=2))
        return 1
    report = json.loads((OUT / "exp_core.json").read_text(encoding="utf-8"))
    fails = assert_props(report)
    summary = {
        "ok": not fails,
        "failed_properties": fails,
        "seconds": elapsed,
        "stdout_tail": proc.stdout[-1000:],
    }
    (OUT / "summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0 if not fails else 2


if __name__ == "__main__":
    raise SystemExit(main())
