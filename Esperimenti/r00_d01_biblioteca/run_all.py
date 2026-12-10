"""D01-F runner: Italian-only library + ingestione; no foreign corpus counts."""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = ROOT / "venv" / "Scripts" / "python.exe"
OUT = ROOT / "results"
LIB = ROOT / "Biblioteca" / "ITALIAN_LIBRARY" / "ITALIAN_LIBRARY.jsonl"
ING = ROOT / "Tracegen_core" / "out" / "ITALIAN_LIBRARY_INGESTED.jsonl"


def run(script: str) -> dict:
    exe = str(PY if PY.exists() else sys.executable)
    t0 = time.perf_counter()
    proc = subprocess.run(
        [exe, str(ROOT / script)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return {
        "script": script,
        "rc": proc.returncode,
        "seconds": round(time.perf_counter() - t0, 3),
        "stderr_tail": (proc.stderr or "")[-500:],
        "EXECUTION_SUCCESS": proc.returncode == 0,
    }


def main() -> int:
    OUT.mkdir(exist_ok=True)
    runs = [
        run("build_italian_library_d01f.py"),
        run("Tracegen_core/run_ingestion_spike.py"),
        run("Tracegen_core/test_ingestion.py"),
        run("build_review_italian_library.py"),
        run("Tracegen_core/proof_offline_independence.py"),
    ]
    if any(not r["EXECUTION_SUCCESS"] for r in runs):
        (OUT / "summary.json").write_text(json.dumps({"ok": False, "runs": runs}, indent=2), encoding="utf-8")
        print(json.dumps(runs, indent=2))
        return 1

    n_lib = sum(1 for l in LIB.open(encoding="utf-8") if l.strip()) if LIB.exists() else 0
    n_ing = sum(1 for l in ING.open(encoding="utf-8") if l.strip()) if ING.exists() else 0
    spike = json.loads((ROOT / "Tracegen_core" / "out" / "INGESTION_SPIKE_REPORT.json").read_text(encoding="utf-8"))
    test = json.loads((ROOT / "Tracegen_core" / "out" / "TEST_INGESTION_REPORT.json").read_text(encoding="utf-8"))

    props = {
        "italian_library_nonempty": n_lib > 0,
        "ingested_nonempty": n_ing > 0,
        "no_fixtures_in_corpus": spike.get("fixtures_in_corpus") is False,
        "dual_run_match": bool(spike.get("dual_run_full_canonical_match")),
        "ingestion_tests": bool(test.get("ok")),
        "offline_no_llm": spike.get("llm_runtime") is False,
    }
    fails = [k for k, v in props.items() if not v]
    summary = {
        "EXECUTION_SUCCESS": True,
        "PROPERTY_PASS": not fails,
        "failed_properties": fails,
        "runs": runs,
        "n_italian_library": n_lib,
        "n_ingested": n_ing,
        "props": props,
        "note": "D01-F Italian-only authentic sources; no translation pipeline",
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0 if not fails else 2


if __name__ == "__main__":
    raise SystemExit(main())
