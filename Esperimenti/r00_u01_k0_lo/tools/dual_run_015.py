"""Due processi indipendenti: confronto output canonici completi (non solo rc)."""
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
    "results/MATH_SUITE_015.json",
    "results/ABLATION_015.json",
    "results/SEARCH_MULTISET_015.json",
    "results/CERTIFICATE_VERIFY.json",
    "results/STATE_TABLE_K0.json",
    "results/PARITY_UI_ENGINE.json",
    "results/SOURCE_K0.json",
    "results/LANGUAGE_K0.json",
    "certificate/UNIVERSE_CERTIFICATE.json",
]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run_in(copy: Path) -> dict:
    # run key steps that rewrite canonical outputs
    cmds = [
        ["lexobj/rebuild_k02.py"],
        ["mcheck/math_suite_015.py"],
        ["lexobj/ablation_015.py"],
        ["search/multiset_015.py"],
        ["semantics/source_k02.py"],
        ["certificate/certifier_v2.py"],
        ["mcheck/state_table_k02.py"],
        ["book/build_micro_book_k02.py"],
        ["tools/parity_ui_engine.py"],
    ]
    rcs = {}
    for c in cmds:
        p = subprocess.run([sys.executable, str(copy / c[0])], cwd=str(copy), capture_output=True, text=True)
        rcs[c[0]] = p.returncode
        if p.returncode != 0:
            rcs["fail_out"] = (p.stdout or "")[-500:] + (p.stderr or "")[-500:]
            break
    hashes = {}
    for rel in CANONICAL:
        p = copy / rel
        hashes[rel] = sha(p) if p.exists() else None
    return {"rcs": rcs, "hashes": hashes}


def main() -> int:
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        a = td / "A"
        b = td / "B"
        ignore = shutil.ignore_patterns("__pycache__", "*.pyc", ".git", "results_k01_frozen", "*.zip")
        shutil.copytree(ROOT, a, ignore=ignore)
        shutil.copytree(ROOT, b, ignore=ignore)
        ra = run_in(a)
        rb = run_in(b)

    mismatches = []
    for rel in CANONICAL:
        if ra["hashes"].get(rel) != rb["hashes"].get(rel):
            mismatches.append({"file": rel, "A": ra["hashes"].get(rel), "B": rb["hashes"].get(rel)})
    # also require all rc 0
    rc_ok = all(v == 0 for k, v in ra["rcs"].items() if k != "fail_out") and all(
        v == 0 for k, v in rb["rcs"].items() if k != "fail_out"
    )
    report = {
        "identical_canonical_outputs": len(mismatches) == 0,
        "rc_ok": rc_ok,
        "mismatches": mismatches,
        "hashes_A": ra["hashes"],
        "note": "confronto SHA256 output completi, non solo exit code",
    }
    (ROOT / "results" / "DUAL_RUN_015.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "identical": report["identical_canonical_outputs"],
        "rc_ok": rc_ok,
        "mismatches": len(mismatches),
    }, indent=2))
    return 0 if report["identical_canonical_outputs"] and rc_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
