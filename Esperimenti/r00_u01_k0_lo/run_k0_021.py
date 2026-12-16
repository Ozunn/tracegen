"""Runner PROMPT 021 — architettura e scalabilita."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run(mod: str) -> dict:
    p = subprocess.run([sys.executable, str(ROOT / mod)], cwd=str(ROOT), capture_output=True, text=True)
    return {"mod": mod, "rc": p.returncode, "out": (p.stdout or "")[-800:], "err": (p.stderr or "")[-400:]}


def main() -> int:
    steps = [
        "mcheck/test_compact_021.py",
        "mcheck/bad_h_enumerate_021.py",
        "architecture/p1_ring_experiment.py",
        "architecture/navigation_profiles_021.py",
        "architecture/density_studies_021.py",
        "catalog/build_thought_catalog.py",
        "architecture/build_probe_html.py",
        "certificate/certifier_v6.py",
        "mcheck/fix_019_metrics.py",
    ]
    rows = []
    for s in steps:
        r = run(s)
        rows.append(r)
        print(s, "rc=", r["rc"])
        if r["rc"] != 0:
            print(r["out"])
            print(r["err"])

    p1 = json.loads((ROOT / "results" / "P1_RING_EXPERIMENT_021.json").read_text(encoding="utf-8"))
    bad = json.loads((ROOT / "results" / "BAD_H_ENUM_021.json").read_text(encoding="utf-8"))
    cat = json.loads((ROOT / "results" / "THOUGHT_CATALOG_SUMMARY.json").read_text(encoding="utf-8"))
    auth_ok = (ROOT / "expansion" / "AUTHORIAL_THOUGHTS.jsonl").exists()
    report = {
        "version": "architecture-021",
        "all_rc0": all(r["rc"] == 0 for r in rows),
        "steps": [{"mod": r["mod"], "rc": r["rc"]} for r in rows],
        "AUTHORIAL_case_ok": auth_ok,
        "zip_case_note": "ZIP 020 poteva fallire su FS case-sensitive; nome canonico AUTHORIAL_THOUGHTS.jsonl",
        "P1_reproduced": p1.get("all_gpt_reproduced"),
        "BAD_H_match": bad.get("gpt_match"),
        "catalog": cat,
        "LOCK": False,
        "K1_official": False,
        "CLAIM": "ARCHITECTURE_RESEARCH_PARTIAL",
    }
    (ROOT / "results" / "RUN_K0_021.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("all_rc0", "CLAIM", "P1_reproduced", "BAD_H_match", "AUTHORIAL_case_ok", "LOCK")}, indent=2))
    return 0 if report["all_rc0"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
