"""Dual-run 020 con wipe output canonici."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANONICAL = [
    "results/METRICS_019_FIXED.json",
    "results/CAPACITY_THEOREMS_020.json",
    "results/THOUGHT_CATALOG_SUMMARY.json",
    "results/BOOK_SCALE_FEASIBILITY.json",
    "results/BOOK_SCALE_FEASIBILITY.md",
    "results/RUN_K0_020.json",
    "catalog/THOUGHT_CATALOG.json",
    "MICRO_BOOK_SCALE_PROBE.html",
]


def sha(p: Path) -> str | None:
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None


def wipe(copy: Path) -> None:
    for rel in CANONICAL:
        p = copy / rel
        if p.exists():
            p.unlink()


def run_copy(copy: Path) -> dict:
    wipe(copy)
    p = subprocess.run([sys.executable, "run_k0_020.py"], cwd=str(copy), capture_output=True, text=True)
    return {"rc": p.returncode, "hashes": {rel: sha(copy / rel) for rel in CANONICAL}}


def main() -> int:
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        a, b = td / "A", td / "B"
        ign = shutil.ignore_patterns("__pycache__", "*.pyc", ".git", "results_k0*_frozen", "*.zip")
        shutil.copytree(ROOT, a, ignore=ign)
        shutil.copytree(ROOT, b, ignore=ign)
        ra, rb = run_copy(a), run_copy(b)
    mism = []
    for rel in CANONICAL:
        if ra["hashes"][rel] is None or rb["hashes"][rel] is None:
            mism.append({"file": rel, "issue": "missing"})
        elif ra["hashes"][rel] != rb["hashes"][rel]:
            mism.append({"file": rel})
    report = {"identical": not mism and ra["rc"] == 0 and rb["rc"] == 0, "mismatches": mism, "rc_A": ra["rc"], "rc_B": rb["rc"]}
    (ROOT / "results" / "DUAL_RUN_020.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"identical": report["identical"], "mismatches": len(mism)}, indent=2))
    return 0 if report["identical"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
