"""Dual-run K0.4: output canonici rigenerati e confrontati."""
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
    "results/ABLATION_017.json",
    "results/EXHAUSTIVE_FIRST_017.json",
    "results/SOURCE_DRIVEN_017.json",
    "results/CERTIFICATE_VERIFY.json",
    "results/STATE_TABLE_K0.json",
    "results/STATE_TABLE_FIXTURE_ABC.json",
    "results/LANGUAGE_K0.json",
    "results/MATH_SUITE_015.json",
    "certificate/UNIVERSE_CERTIFICATE.json",
    "certificate/EDITORIAL_ATTESTATION.json",
]


def sha(p: Path) -> str | None:
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None


def run_copy(copy: Path) -> dict:
    p = subprocess.run([sys.executable, "run_k0_017.py"], cwd=str(copy), capture_output=True, text=True)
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
            mism.append({"file": rel, "A": ra["hashes"][rel], "B": rb["hashes"][rel]})
    report = {"identical": not mism and ra["rc"] == 0 and rb["rc"] == 0, "mismatches": mism, "rc_A": ra["rc"], "rc_B": rb["rc"]}
    (ROOT / "results" / "DUAL_RUN_017.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"identical": report["identical"], "mismatches": len(mism)}, indent=2))
    return 0 if report["identical"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
