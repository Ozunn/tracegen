"""Runner REVIEW_FIXTURE K0/LO."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))


def run(mod: str) -> dict:
    t0 = time.time()
    p = subprocess.run([sys.executable, mod], cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    return {"mod": mod, "rc": p.returncode, "seconds": round(time.time() - t0, 3), "tail": (p.stdout or "")[-400:]}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    steps = [
        "mcheck/abstract_fixtures.py",
        "semantics/g2_v2.py",
        "lexobj/build_from_u01.py",
        "compose/ccg_spike.py",
        "compose/language_k0.py",
        "semantics/source_k0.py",
        "search/inverse_k0.py",
        "book/build_micro_book_k0.py",
    ]
    results = []
    for s in steps:
        r = run(s)
        results.append(r)
        if r["rc"] != 0:
            print(json.dumps({"failed": s, **r}, indent=2))
            (ROOT / "results" / "RUN_K0_LO.json").write_text(json.dumps({"steps": results}, indent=2) + "\n", encoding="utf-8")
            return r["rc"]

    # inventory coverage
    cov = {
        "gender": {"resource": "Morph-it! / U01 morph", "coverage": "PARTIAL_IMPORT", "missing": "full Morph-it readings for all forms"},
        "person": {"resource": "Morph-it!", "coverage": "PARTIAL"},
        "valency": {"resource": "frames U01 / readings", "coverage": "DERIVED_CANDIDATE"},
        "combinatory_type": {"resource": "LO rules / CCG spike", "coverage": "TESTED_IN_DOMAIN for flex"},
        "senses": {"resource": "Concept Library", "coverage": "PARTIAL"},
    }
    (ROOT / "results" / "PROFILE_COVERAGE.md").write_text(
        "# PROFILE_COVERAGE\n\n" + "\n".join(f"- **{k}**: {v}" for k, v in cov.items()) + "\n",
        encoding="utf-8",
    )

    # certificate
    cfg = ROOT / "book" / "config_k0.json"
    exact = json.loads((ROOT / "results" / "EXACT_VERIFICATION.json").read_text(encoding="utf-8"))
    hashes = {
        "language": "results/LANGUAGE_K0.json",
        "config": "book/config_k0.json",
        "readings": "lexobj/data/READINGS.jsonl",
        "concept": "data/CONCEPT_LIBRARY_K0.jsonl",
    }
    cert = {
        "universe": "U01-K0",
        "version": "k0.1",
        "status": "CERTIFICATE_PROPOSED",
        "lock_eligible": False,
        "level": {
            "A_MATH_TEST_PASS": True,
            "B_KERNEL_PASS": bool(exact.get("verifier", {}).get("M4")),
            "C_SOURCE_PIPELINE_PASS": False,
            "C_note": "fonte collegata ma interpretazione PARTIAL; non C completo",
        },
        "properties": {
            "M0": True,
            "M1": "PARTIAL",
            "M2": True,
            "M3": True,
            "M4": exact.get("verifier", {}).get("M4"),
            "M5": "NOT_TESTED_FULL",
            "B": exact.get("verifier", {}).get("B"),
            "profile": "P3",
        },
        "hashes": hashes,
        "hashes_sha256": {k: sha(ROOT / v) for k, v in hashes.items() if (ROOT / v).exists()},
        "config_id": json.loads(cfg.read_text(encoding="utf-8")).get("config_id") if cfg.exists() else None,
    }
    (ROOT / "certificate" / "UNIVERSE_CERTIFICATE.json").write_text(json.dumps(cert, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (ROOT / "certificate" / "UNIVERSE_MANIFEST.json").write_text(
        json.dumps({"universe": "U01-K0", "status": "CANDIDATE", "certificate": cert["status"]}, indent=2) + "\n",
        encoding="utf-8",
    )

    # dual run abstract
    a1 = run("mcheck/abstract_fixtures.py")
    a2 = run("mcheck/abstract_fixtures.py")
    dual = {"run1_rc": a1["rc"], "run2_rc": a2["rc"], "identical_rc": a1["rc"] == a2["rc"] == 0}
    cert_v = run("certificate/CERTIFICATE_VERIFIER.py")
    results.extend([{"dual": dual}, cert_v])

    summary = {
        "steps_ok": all(r.get("rc", 1) == 0 for r in results if "rc" in r),
        "level_A": True,
        "level_B": cert["level"]["B_KERNEL_PASS"],
        "level_C": False,
        "M4": cert["properties"]["M4"],
        "B": cert["properties"]["B"],
        "dual": dual,
        "cert_verifier_rc": cert_v["rc"],
    }
    (ROOT / "results" / "RUN_K0_LO.json").write_text(json.dumps({"summary": summary, "steps": results}, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0 if summary["steps_ok"] and cert_v["rc"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
