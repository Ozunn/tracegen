"""Runner consolidamento K0 PROMPT 015."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run(mod: str) -> dict:
    p = subprocess.run([sys.executable, str(ROOT / mod)], cwd=str(ROOT), capture_output=True, text=True)
    return {"mod": mod, "rc": p.returncode, "stdout": (p.stdout or "")[-2000:], "stderr": (p.stderr or "")[-1000:]}


def main() -> int:
    steps = [
        "lexobj/rebuild_k02.py",
        "mcheck/math_suite_015.py",
        "semantics/g2_typed.py",
        "lexobj/ablation_015.py",
        "search/multiset_015.py",
        "semantics/source_k02.py",
        "certificate/certifier_v2.py",
        "mcheck/state_table_k02.py",
        "book/build_micro_book_k02.py",
        "tools/parity_ui_engine.py",
    ]
    rows = []
    for s in steps:
        r = run(s)
        rows.append(r)
        print(s, "rc=", r["rc"])
        if r["rc"] != 0:
            print(r["stdout"])
            print(r["stderr"])

    # properties M0-M5 for historic config
    from compose.closed_k02 import closed_fn
    from compose.engine import analyze_sequence, compile_L, load_db
    from mcheck.independent_enum_v2 import enumerate_p3
    from mcheck.verifier_v3 import analyze_p3

    cfg = json.loads((ROOT / "book" / "config_k0.json").read_text(encoding="utf-8"))
    occ = []
    for p in cfg["pages"]:
        occ.extend(p["occurrences"])
    v = analyze_p3(occ, closed_fn)
    e = enumerate_p3(occ, closed_fn)
    db = load_db()
    L = compile_L(db)
    six = []
    for perm in [
        ["tutto", "cambia", "oggi"],
        ["tutto", "oggi", "cambia"],
        ["cambia", "tutto", "oggi"],
        ["cambia", "oggi", "tutto"],
        ["oggi", "tutto", "cambia"],
        ["oggi", "cambia", "tutto"],
    ]:
        six.append(analyze_sequence(db, perm))

    props = {
        "M0": v["M0"],
        "M1": "MATHEMATICAL_KERNEL_ONLY",
        "M2": all(s.get("status") == "PASS_IN_DOMAIN" for s in six),
        "M3": v.get("M3"),
        "M4": v["M4"],
        "M4_status": v["M4_status"],
        "M5": "NO_POST_CLOSURE_MOVES",
        "B": v["B"],
        "paths": e["paths"],
        "paths_with_closure": e["paths_with_closure"],
        "language_n": L["n"],
        "six_perms": [
            {"forms": s["forms"], "mark": s.get("mark"), "formula": s.get("formula"), "status": s.get("status")}
            for s in six
        ],
    }
    level = {
        "A": (ROOT / "results" / "MATH_SUITE_015.json").exists()
        and json.loads((ROOT / "results" / "MATH_SUITE_015.json").read_text(encoding="utf-8")).get("level_A_math"),
        "B": False,  # profiles yes, but source+full cert editorial not complete → not LEVEL_B_FULL
        "B_partial": True,
        "C": False,
        "note": "LEVEL B linguistico parziale (profili+composizione+cert fail-closed); non FULL; C no",
    }
    # B criterion: profiles drive + compositional + G0-G3 + cert + universal verify
    abl = json.loads((ROOT / "results" / "ABLATION_015.json").read_text(encoding="utf-8"))
    cert = json.loads((ROOT / "results" / "CERTIFICATE_VERIFY.json").read_text(encoding="utf-8"))
    parity = json.loads((ROOT / "results" / "PARITY_UI_ENGINE.json").read_text(encoding="utf-8"))
    level["B_components"] = {
        "profiles_drive_engine": abl.get("profiles_drive_engine"),
        "fail_closed_cert": cert.get("fail_closed"),
        "parity": parity.get("parity_ok"),
        "M4_TRUE": props["M4"],
        "compositional_distinct_verbs": len({s["formula"] for s in six}) == 1,  # same verb cambia
    }
    # distinct formulas for cambia/nasce/dura
    formulas = {
        "cambia": analyze_sequence(db, ["tutto", "cambia", "oggi"]).get("formula"),
        "nasce": analyze_sequence(db, ["tutto", "nasce", "oggi"]).get("formula"),
        "dura": analyze_sequence(db, ["tutto", "dura", "oggi"]).get("formula"),
    }
    level["distinct_verb_formulas"] = formulas
    level["B_linguistic_kernel"] = (
        abl.get("profiles_drive_engine")
        and cert.get("fail_closed")
        and parity.get("parity_ok")
        and props["M4"]
        and formulas["cambia"] != formulas["nasce"]
        and formulas["nasce"] != formulas["dura"]
    )
    # Still not LEVEL_B_FULL without editorial approval / full G3 depth — mark PARTIAL
    level["LEVEL_CLAIM"] = "PARTIAL"
    if level["A"] and level["B_linguistic_kernel"] and not level["C"]:
        level["LEVEL_CLAIM"] = "KERNEL_PASS / SOURCE_PIPELINE_PARTIAL"
    if not level["B_linguistic_kernel"]:
        level["LEVEL_CLAIM"] = "PARTIAL"

    report = {
        "version": "k0.2",
        "steps": [{"mod": r["mod"], "rc": r["rc"]} for r in rows],
        "all_rc0": all(r["rc"] == 0 for r in rows),
        "properties": props,
        "level": level,
        "LOCK": False,
        "LO": "CLOSED_TECHNICAL_BRANCH",
        "roadmap": "R00 PARTIAL / U01 PARTIAL / K0 CANDIDATE",
    }
    (ROOT / "results" / "RUN_K0_015.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "all_rc0": report["all_rc0"],
        "LEVEL": level["LEVEL_CLAIM"],
        "M4": props["M4"],
        "B": props["B"],
        "LOCK": False,
    }, indent=2))
    return 0 if report["all_rc0"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
