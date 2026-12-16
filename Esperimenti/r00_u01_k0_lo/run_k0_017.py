"""Runner gate K0.4 PROMPT 017."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run(mod: str) -> dict:
    p = subprocess.run([sys.executable, str(ROOT / mod)], cwd=str(ROOT), capture_output=True, text=True)
    return {"mod": mod, "rc": p.returncode, "out": (p.stdout or "")[-1200:], "err": (p.stderr or "")[-600:]}


def main() -> int:
    steps = [
        "lexobj/ablation_016.py",
        "lexobj/ablation_017.py",
        "semantics/g2_data.py",
        "semantics/source_k04.py",
        "tools/compare_L_closed_016.py",
        "search/source_driven_017.py",
        "search/exhaustive_first_017.py",
        "search/pressure_n4_016.py",
        "mcheck/math_suite_015.py",
        "certificate/certifier_v4.py",
        "mcheck/state_table_k04.py",
        "book/build_micro_book_k03.py",
        "tools/parity_ui_engine_016.py",
    ]
    rows = []
    for s in steps:
        r = run(s)
        rows.append(r)
        print(s, "rc=", r["rc"])
        if r["rc"] != 0:
            print(r["out"])
            print(r["err"])

    abl17 = json.loads((ROOT / "results" / "ABLATION_017.json").read_text(encoding="utf-8"))
    cert = json.loads((ROOT / "results" / "CERTIFICATE_VERIFY.json").read_text(encoding="utf-8"))
    ex = json.loads((ROOT / "results" / "EXHAUSTIVE_FIRST_017.json").read_text(encoding="utf-8"))
    src = json.loads((ROOT / "results" / "SOURCE_DRIVEN_017.json").read_text(encoding="utf-8"))
    stfix = json.loads((ROOT / "results" / "STATE_TABLE_FIXTURE_ABC.json").read_text(encoding="utf-8"))
    tech = json.loads((ROOT / "certificate" / "UNIVERSE_CERTIFICATE.json").read_text(encoding="utf-8"))
    editorial = json.loads((ROOT / "certificate" / "EDITORIAL_ATTESTATION.json").read_text(encoding="utf-8"))

    level_b_tech = bool(abl17.get("all_pass") and cert.get("fail_closed") and tech["properties"]["M4"] and stfix.get("ok"))
    claim = "PARTIAL"
    if level_b_tech and editorial.get("status") == "PENDING":
        claim = "CERTIFICATE_PROPOSED"
    report = {
        "version": "k0.4",
        "steps": [{"mod": r["mod"], "rc": r["rc"]} for r in rows],
        "all_rc0": all(r["rc"] == 0 for r in rows),
        "ablation_017": abl17.get("all_pass"),
        "cert_fail_closed": cert.get("fail_closed"),
        "best": (src.get("best") or {}).get("forms"),
        "M4": tech["properties"]["M4"],
        "B": tech["properties"]["B"],
        "B_kind": tech["properties"]["B_kind"],
        "exhaustive_sat3": ex["by_n"]["3"]["sat"],
        "exhaustive_sat4": ex["by_n"]["4"]["sat"],
        "editorial": editorial.get("status"),
        "LEVEL_B_technical": level_b_tech,
        "LEVEL_B_FULL": False,
        "LEVEL_C": False,
        "LEVEL_C_eligible_extract": True,
        "CLAIM": claim,
        "LOCK": False,
        "browser_tests_executed_here": False,
        "browser_note": "GPT ha eseguito Playwright 6/6 su K0.3; questo runner non ha automation browser locale obbligatoria",
    }
    (ROOT / "results" / "RUN_K0_017.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("all_rc0", "CLAIM", "LEVEL_B_technical", "M4", "B", "best", "LOCK")}, indent=2, ensure_ascii=False))
    return 0 if report["all_rc0"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
