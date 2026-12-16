"""Ricerca multinsiemi N=3: baseline storica R_FLEX + riesecuzione K0.2."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from compose.closed_k02 import closed_fn, evaluate_forms  # noqa: E402
from compose.engine import compile_L, load_db  # noqa: E402
from mcheck.independent_enum_v2 import enumerate_p3  # noqa: E402
from mcheck.three_valued import FALSE, TRUE  # noqa: E402
from mcheck.verifier_v3 import analyze_p3  # noqa: E402


HISTORIC_FORMS = ["tutto", "cambia", "nasce", "dura", "oggi"]


def historic_r_flex_closed(forms: list[str]) -> str:
    """Baseline storica: CAT statico INDEF+V1+ADV qualsiasi ordine, len>=3."""
    CAT = {"tutto": "INDEF", "cambia": "V1", "nasce": "V1", "dura": "V1", "oggi": "ADV"}
    if len(forms) < 3:
        return FALSE
    if any(f not in CAT for f in forms):
        return FALSE
    cats = sorted(CAT[f] for f in forms)
    return TRUE if cats == ["ADV", "INDEF", "V1"] else FALSE


def all_multisets(forms: list[str], n: int = 3):
    return list(itertools.combinations_with_replacement(forms, n))


def main() -> int:
    # A baseline storica 35 multisets
    multi = all_multisets(HISTORIC_FORMS, 3)
    assert len(multi) == 35
    sat_hist = []
    nonsat_hist = []
    for m in multi:
        occ = [{"occ_id": f"o{i}", "form": f} for i, f in enumerate(m)]
        v = analyze_p3(occ, historic_r_flex_closed)
        if v["M4_status"] == "M4_TRUE":
            sat_hist.append(list(m))
        else:
            nonsat_hist.append({"forms": list(m), "status": v["M4_status"]})

    # B riesecuzione con motore profilato K0.2
    db = load_db()
    sat_k02 = []
    nonsat_k02 = []
    details = []
    for m in multi:
        occ = [{"occ_id": f"o{i}", "form": f} for i, f in enumerate(m)]
        v = analyze_p3(occ, closed_fn)
        e = enumerate_p3(occ, closed_fn)
        row = {
            "forms": list(m),
            "verifier": v["M4_status"],
            "enum": e["M4_status"],
            "B": v["B"],
            "agree": v["M4_status"] == e["M4_status"],
        }
        # sample derivations for perms if size 3 distinct
        if len(set(m)) == 3:
            row["perm_status"] = {
                " ".join(p): evaluate_forms(list(p))["closed"] for p in itertools.permutations(m)
            }
        details.append(row)
        if v["M4_status"] == "M4_TRUE":
            sat_k02.append(list(m))
        else:
            nonsat_k02.append(row)

    L = compile_L(db)
    # historic candidate
    hist_cand = ["tutto", "cambia", "oggi"]
    occ_h = [{"occ_id": f"o{i}", "form": f} for i, f in enumerate(hist_cand)]
    v_h = analyze_p3(occ_h, closed_fn)
    e_h = enumerate_p3(occ_h, closed_fn)

    report = {
        "historic_baseline": {
            "n_multisets": 35,
            "sat": len(sat_hist),
            "nonsat": len(nonsat_hist),
            "sat_forms": sat_hist,
            "matches_gpt_3_32": len(sat_hist) == 3 and len(nonsat_hist) == 32,
        },
        "k02_profiled": {
            "sat": len(sat_k02),
            "nonsat": len(nonsat_k02),
            "sat_forms": sat_k02,
            "details": details,
        },
        "historic_candidate": {
            "forms": hist_cand,
            "M4_status": v_h["M4_status"],
            "B": v_h["B"],
            "enum": e_h["M4_status"],
            "paths": e_h["paths"],
            "MATHEMATICAL_KERNEL_ONLY": True,
        },
        "language_n": L["n"],
        "inventory": L["inventory"],
    }
    out = ROOT / "results" / "SEARCH_MULTISET_015.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "historic_sat": len(sat_hist),
        "historic_nonsat": len(nonsat_hist),
        "gpt_match": report["historic_baseline"]["matches_gpt_3_32"],
        "k02_sat": len(sat_k02),
        "candidate": v_h["M4_status"],
        "B": v_h["B"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
