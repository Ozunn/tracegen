"""Dual-run K0.3: confronta output canonici prodotti, non file assenti."""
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
    "results/ABLATION_016.json",
    "results/L_CLOSED_COMPARE.json",
    "results/SOURCE_DRIVEN_016.json",
    "results/PRESSURE_N4_016.json",
    "results/MATH_SUITE_015.json",
    "results/CERTIFICATE_VERIFY.json",
    "results/STATE_TABLE_K0.json",
    "results/PARITY_UI_ENGINE.json",
    "results/LANGUAGE_K0.json",
    "certificate/UNIVERSE_CERTIFICATE.json",
]


def sha(p: Path) -> str | None:
    if not p.exists():
        return None
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run_copy(copy: Path) -> dict:
    p = subprocess.run([sys.executable, "run_k0_016.py"], cwd=str(copy), capture_output=True, text=True)
    hashes = {rel: sha(copy / rel) for rel in CANONICAL}
    missing = [rel for rel, h in hashes.items() if h is None]
    return {"rc": p.returncode, "hashes": hashes, "missing": missing}


def main() -> int:
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        a, b = td / "A", td / "B"
        ign = shutil.ignore_patterns("__pycache__", "*.pyc", ".git", "results_k01_frozen", "results_k02_frozen", "*.zip")
        shutil.copytree(ROOT, a, ignore=ign)
        shutil.copytree(ROOT, b, ignore=ign)
        ra, rb = run_copy(a), run_copy(b)
    mismatches = []
    for rel in CANONICAL:
        if ra["hashes"][rel] is None or rb["hashes"][rel] is None:
            mismatches.append({"file": rel, "issue": "missing_output"})
        elif ra["hashes"][rel] != rb["hashes"][rel]:
            mismatches.append({"file": rel, "A": ra["hashes"][rel], "B": rb["hashes"][rel]})
    report = {
        "identical_canonical_outputs": len(mismatches) == 0 and ra["rc"] == 0 and rb["rc"] == 0,
        "rc_A": ra["rc"],
        "rc_B": rb["rc"],
        "mismatches": mismatches,
        "note": "due file assenti non contano come identici",
    }
    (ROOT / "results" / "DUAL_RUN_016.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"identical": report["identical_canonical_outputs"], "mismatches": len(mismatches)}, indent=2))
    return 0 if report["identical_canonical_outputs"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
