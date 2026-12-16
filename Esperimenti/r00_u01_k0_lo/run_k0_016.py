"""Runner K0.3 PROMPT 016."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run(mod: str) -> dict:
    p = subprocess.run([sys.executable, str(ROOT / mod)], cwd=str(ROOT), capture_output=True, text=True)
    return {"mod": mod, "rc": p.returncode, "out": (p.stdout or "")[-1500:], "err": (p.stderr or "")[-800:]}


def main() -> int:
    steps = [
        "lexobj/rebuild_k03.py",
        "lexobj/ablation_016.py",
        "semantics/g2_data.py",
        "tools/compare_L_closed_016.py",
        "search/source_driven_016.py",
        "search/pressure_n4_016.py",
        "mcheck/math_suite_015.py",
        "certificate/certifier_v3.py",
        "mcheck/state_table_k03.py",
        "book/build_micro_book_k03.py",
        "tools/parity_ui_engine_016.py",
    ]
    rows = [run(s) for s in steps]
    for r in rows:
        print(r["mod"], "rc=", r["rc"])
        if r["rc"] != 0:
            print(r["out"])
            print(r["err"])

    abl = json.loads((ROOT / "results" / "ABLATION_016.json").read_text(encoding="utf-8"))
    src = json.loads((ROOT / "results" / "SOURCE_K0.json").read_text(encoding="utf-8"))
    cert = json.loads((ROOT / "results" / "CERTIFICATE_VERIFY.json").read_text(encoding="utf-8"))
    Lcmp = json.loads((ROOT / "results" / "L_CLOSED_COMPARE.json").read_text(encoding="utf-8"))
    press = json.loads((ROOT / "results" / "PRESSURE_N4_016.json").read_text(encoding="utf-8"))
    math = json.loads((ROOT / "results" / "MATH_SUITE_015.json").read_text(encoding="utf-8"))
    parity = json.loads((ROOT / "results" / "PARITY_UI_ENGINE.json").read_text(encoding="utf-8"))
    best = src.get("authentic_attempt")

    level = {
        "A": math.get("level_A_math") is True,
        "B": bool(
            abl.get("all_pass")
            and cert.get("fail_closed")
            and Lcmp.get("ok")
            and best
            and best.get("M4_status") == "M4_TRUE"
            and parity.get("parity_ok")
        ),
        "B_full_editorial": False,
        "C": False,
        "C_reason": "SOURCE_CONCEPT_EXTRACT con perdite dichiarate; supervisione GPT richiesta",
        "CLAIM": "PARTIAL",
    }
    if level["A"] and level["B"] and not level["C"]:
        level["CLAIM"] = "LEVEL_B_TECHNICAL_PASS / SOURCE_PIPELINE_EXTRACT_CANDIDATE"
    if not level["B"]:
        level["CLAIM"] = "PARTIAL"

    report = {
        "version": "k0.3",
        "steps": [{"mod": r["mod"], "rc": r["rc"]} for r in rows],
        "all_rc0": all(r["rc"] == 0 for r in rows),
        "ablation_all_pass": abl.get("all_pass"),
        "L_compare_ok": Lcmp.get("ok"),
        "cert_fail_closed": cert.get("fail_closed"),
        "pressure_n4_ok": press.get("matches_expected"),
        "best_nucleus": (best or {}).get("concept_id"),
        "best_forms": (best or {}).get("candidate_multiset"),
        "best_M4": (best or {}).get("M4_status"),
        "best_B": (best or {}).get("B"),
        "best_B_kind": (best or {}).get("B_kind"),
        "historic_M4": src.get("decision", {}).get("historic_kernel_M4"),
        "level": level,
        "LOCK": False,
        "pipeline_integralmente_verde": False,
        "note": "rc=0 non implica pipeline integralmente verde / LEVEL C",
    }
    (ROOT / "results" / "RUN_K0_016.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("all_rc0", "level", "best_nucleus", "best_M4", "best_B", "LOCK", "pipeline_integralmente_verde")}, indent=2, ensure_ascii=False))
    return 0 if report["all_rc0"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
