"""Runner gate K0 expansion PROMPT 019."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run(mod: str) -> dict:
    p = subprocess.run([sys.executable, str(ROOT / mod)], cwd=str(ROOT), capture_output=True, text=True)
    return {"mod": mod, "rc": p.returncode, "out": (p.stdout or "")[-1000:], "err": (p.stderr or "")[-500:]}


def main() -> int:
    steps = [
        "mcheck/test_m2_m3_018.py",
        "mcheck/test_preflight_019.py",
        "mcheck/abstract_n4_019.py",
        "certificate/certifier_v6.py",
        "lexobj/ablation_017.py",
        "mcheck/math_suite_015.py",
        "semantics/source_k04.py",
        "expansion/search_n4.py",
        "book/build_micro_book_expansion.py",
        "mcheck/state_table_k04.py",
        "book/build_micro_book_k03.py",
    ]
    rows = []
    for s in steps:
        r = run(s)
        rows.append(r)
        print(s, "rc=", r["rc"])
        if r["rc"] != 0:
            print(r["out"])
            print(r["err"])

    pre = json.loads((ROOT / "results" / "TEST_PREFLIGHT_019.json").read_text(encoding="utf-8"))
    absr = json.loads((ROOT / "results" / "ABSTRACT_N4_019.json").read_text(encoding="utf-8"))
    exp = json.loads((ROOT / "results" / "EXPANSION_SEARCH_019.json").read_text(encoding="utf-8"))
    cert = json.loads((ROOT / "results" / "CERTIFICATE_VERIFY.json").read_text(encoding="utf-8"))
    editorial = json.loads((ROOT / "certificate" / "EDITORIAL_ATTESTATION.json").read_text(encoding="utf-8"))
    best = exp.get("best") or {}

    report = {
        "version": "k0.6-expansion-019",
        "steps": [{"mod": r["mod"], "rc": r["rc"]} for r in rows],
        "all_rc0": all(r["rc"] == 0 for r in rows),
        "preflight": {"passed": pre.get("passed"), "n": pre.get("n")},
        "math_control": absr.get("claim"),
        "expansion_sat": exp.get("sat_count"),
        "examined": exp.get("candidates_examined"),
        "best_forms": best.get("forms"),
        "best_by_k": best.get("by_k"),
        "best_B": best.get("B"),
        "claims": exp.get("claims"),
        "cert_fail_closed": cert.get("fail_closed"),
        "book_certified_k0": cert.get("book_certified"),
        "editorial": editorial.get("status"),
        "LEVEL_B_FULL": False,
        "LEVEL_C": False,
        "LOCK": False,
        "K1_official": False,
        "CLAIM": "EXPANSION_PROBE_PARTIAL",
    }
    (ROOT / "results" / "RUN_K0_019.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in (
        "all_rc0", "CLAIM", "math_control", "expansion_sat", "best_forms", "best_by_k", "LOCK", "K1_official"
    )}, indent=2, ensure_ascii=False))
    return 0 if report["all_rc0"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
