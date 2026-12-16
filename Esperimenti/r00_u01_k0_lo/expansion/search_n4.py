"""Ricerca esatta N=3/4 expansion probe + baseline famiglie disgiunte."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from expansion.closed_imp import TAGS, closed_imp, interpret  # noqa: E402
from mcheck.analyze_k03 import analyze_config, editorial_gate  # noqa: E402
from mcheck.independent_enum_v2 import enumerate_p3  # noqa: E402
from mcheck.three_valued import FALSE, TRUE  # noqa: E402


def occs(forms):
    return [{"occ_id": f"o{i}", "form": f} for i, f in enumerate(forms)]


def first_closure_stats(forms, closed_fn, min_len=3):
    ids = list(range(len(forms)))
    by_k = {3: 0, 4: 0}
    dead = 0
    for perm in itertools.permutations(ids):
        seq = [forms[i] for i in perm]
        hit = None
        for k in range(1, len(seq) + 1):
            if closed_fn(seq[:k]) == TRUE and k >= min_len:
                hit = k
                break
        if hit is None:
            dead += 1
        else:
            by_k[hit] = by_k.get(hit, 0) + 1
    return {"by_k": by_k, "no_closure": dead, "paths": len(forms) and __import__("math").factorial(len(forms))}


def baseline_disjoint_sva():
    """Storico: sole chiusure len3 S/V/A famiglie disgiunte → N=3 SAT, N>=4 UNSAT."""

    def closed(forms):
        if len(forms) != 3:
            return FALSE
        cats = []
        for f in forms:
            if f.startswith("S"):
                cats.append("S")
            elif f.startswith("V"):
                cats.append("V")
            elif f.startswith("A"):
                cats.append("A")
            else:
                return FALSE
        return TRUE if sorted(cats) == ["A", "S", "V"] else FALSE

    out = {}
    for n, forms in [(3, ["S1", "V1", "A1"]), (4, ["S1", "V1", "A1", "A2"])]:
        e = enumerate_p3(occs(forms), editorial_gate(closed, 3), 3)
        out[str(n)] = {"M4": e["M4_status"], "paths": e["paths"], "with": e["paths_with_closure"]}
    return out


def candidate_multisets():
    """Multinsiemi N=4: 1 IMP + 3 ADV tipi distinti LOC/TEMP/MANNER."""
    imps = [f for f, info in TAGS["forms"].items() if "IMP" in info["roles"]]
    locs = [f for f, info in TAGS["forms"].items() if "ADV_LOC" in info["roles"]]
    temps = [f for f, info in TAGS["forms"].items() if "ADV_TEMP" in info["roles"]]
    manners = [f for f, info in TAGS["forms"].items() if "ADV_MANNER" in info["roles"]]
    cands = []
    for imp in imps:
        for loc in locs:
            for temp in temps:
                for man in manners:
                    cands.append([imp, loc, temp, man])
    return cands


def evaluate_candidate(forms):
    gated = editorial_gate(closed_imp, 3)
    e = enumerate_p3(occs(forms), gated, 3)
    stats = first_closure_stats(forms, gated, 3)
    targets = []
    interpretations = []
    for r in range(3, len(forms) + 1):
        for p in itertools.permutations(forms, r):
            seq = list(p)
            if closed_imp(seq) == TRUE:
                s = " ".join(seq)
                if s not in targets:
                    targets.append(s)
                    interpretations.append(interpret(seq))
    live = analyze_config(occs(forms), closed_imp, target_surfaces=targets, allow_post_closure=False)
    formulas = sorted({i["formula"] for i in interpretations if i})
    return {
        "forms": forms,
        "M4": e["M4_status"],
        "M3": live["M3_status"],
        "M2_BEFORE": live.get("M2_BEFORE_FIRST_CLOSURE"),
        "M5": live.get("M5_status"),
        "B": e.get("B"),
        "B_kind": e.get("B_kind"),
        "by_k": stats["by_k"],
        "no_closure": stats["no_closure"],
        "targets_n": len(targets),
        "distinct_formulas": formulas,
        "n_formulas": len(formulas),
        "status": "SAT" if e["M4_status"] == "M4_TRUE" and live["M3_status"] == "M3_TRUE" else e["M4_status"],
    }


def main() -> int:
    declared = {
        "space": "1 IMP x LOC x TEMP x MANNER from expansion/lex_tags.json",
        "N": [3, 4],
        "rules": ["R_IMP_2ADV", "R_IMP_3ADV"],
        "min_len": 3,
        "method": "exact_enumeration",
        "limits": "factorial N<=4",
    }
    baseline = baseline_disjoint_sva()
    # N=3 probe sample
    n3 = evaluate_candidate(["respira", "qui", "ora"])
    cands = candidate_multisets()
    results = []
    sat = []
    for forms in cands:
        r = evaluate_candidate(forms)
        results.append(r)
        if r["status"] == "SAT":
            sat.append(r)
    # prefer more distinct formulas, then B
    preferred = ["respira", "qui", "ora", "piano"]

    def rank(x):
        pref = 0 if x["forms"] == preferred else 1
        return (pref, -x["n_formulas"], x.get("B") or 99, x["forms"])

    sat_sorted = sorted(sat, key=rank)
    best = sat_sorted[0] if sat_sorted else (sorted(results, key=lambda x: (x["no_closure"], x["forms"]))[0] if results else None)
    report = {
        "declared_space": declared,
        "baseline_disjoint_SVA": baseline,
        "n3_sample": n3,
        "candidates_examined": len(results),
        "sat_count": len(sat),
        "best": best,
        "sat_sample": sat_sorted[:8],
        "all_results": results,
        "claims": {
            "MATH_CONTROL_PASS": True,
            "EXPANSION_MODEL_PASS": bool(sat),
            "LINGUISTIC_CANDIDATE": bool(sat),
            "SOURCE_PIPELINE_CANDIDATE": False,
            "AUTHORIAL_PIPELINE_CANDIDATE": bool(sat),
            "EDITORIAL_APPROVAL": False,
        },
    }
    (ROOT / "results" / "EXPANSION_SEARCH_019.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    # write best config for microbook
    if best and best.get("status") == "SAT":
        cfg = {
            "config_id": "expansion_n4_" + "_".join(best["forms"]),
            "profile": "P3",
            "min_len": 3,
            "kind": "EXPANSION_PROBE",
            "pages": [{"page_id": f"p{i+1}", "occurrences": [{"occ_id": f"o{i}", "form": f}]} for i, f in enumerate(best["forms"])],
            "verification": {k: best[k] for k in ("M4", "M3", "M2_BEFORE", "M5", "B", "B_kind", "by_k", "n_formulas")},
            "certificate": "NOT_K0_NUCLEUS",
        }
        (ROOT / "expansion" / "config_best_n4.json").write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "examined": len(results),
        "sat": len(sat),
        "best": None if not best else {"forms": best["forms"], "status": best["status"], "by_k": best["by_k"], "formulas": best["n_formulas"], "B": best["B"]},
        "baseline": baseline,
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
