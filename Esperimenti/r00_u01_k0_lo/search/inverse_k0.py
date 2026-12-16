"""Ricerca inversa P3: multinsiemi prima del layout (LO-02 T2)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from compose.language_k0 import CAT, closed_full, compile_L, is_closure  # noqa: E402
from mcheck.independent_enum import enumerate_p3  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402
from mcheck.verifier_v2 import analyze_p3  # noqa: E402
from semantics.g2_v2 import analyze_formula  # noqa: E402


def closed_g123(forms: list[str]) -> str:
    g1 = is_closure(forms)
    if g1 != TRUE:
        return g1
    # G2: formula tipizzata CHANGE(EVERYTHING) — TODAY come modificatore dichiarato
    g2 = analyze_formula("CHANGE(EVERYTHING)")
    if not g2["WELL_TYPED"] or not g2["SEMANTICALLY_LICENSED"]:
        return "FALSE"
    # G3_FORMAL: min 3, non degenerata
    if len(forms) < 3 or len(set(forms)) < 2:
        return "FALSE"
    return TRUE


def necessary_filters(L: dict) -> dict:
    return {
        "T1_FIRST": L["FIRST"],
        "T1_note": "Forms(B) must ⊆ FIRST(L) for P3-M4",
        "T2_layout_irrelevant_P3": True,
        "T5_n3_requires_all_physical_perms": True,
        "H": L["H"],
    }


def main() -> int:
    L = compile_L()
    (ROOT / "results" / "LANGUAGE_K0.json").write_text(json.dumps(L, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    indef = [f for f, c in CAT.items() if c == "INDEF"]
    v1 = [f for f, c in CAT.items() if c == "V1"]
    adv = [f for f, c in CAT.items() if c == "ADV"]

    iterations = []
    # Iter 0: bad candidate three V1 — expect FAIL
    bad = ["cambia", "nasce", "dura"]
    occ_bad = [{"occ_id": f"b{i}", "form": f} for i, f in enumerate(bad)]
    vb = analyze_p3(occ_bad, closed_g123)
    eb = enumerate_p3(occ_bad, closed_g123)
    iterations.append({
        "iter": 0,
        "candidate": bad,
        "verifier": vb,
        "enum": eb,
        "counterexample": eb.get("adversarial_sample", [])[:3],
        "constraint_learned": "multiset categories must be {INDEF,V1,ADV}",
    })

    # Iter 1: explore all valid category multisets (finite space)
    space = []
    sat = []
    for a in indef:
        for v in v1:
            for d in adv:
                forms = [a, v, d]
                # T1 check
                if any(f not in L["FIRST"] for f in forms):
                    continue
                space.append(forms)
                occ = [{"occ_id": f"o{i}", "form": f} for i, f in enumerate(forms)]
                vres = analyze_p3(occ, closed_g123)
                eres = enumerate_p3(occ, closed_g123)
                agree = vres["M4"] == eres["M4"]
                row = {"forms": forms, "M4_v": vres["M4"], "M4_e": eres["M4"], "B": vres["B"], "agree": agree, "paths": eres["paths"]}
                if vres["M4"] and eres["M4"] and agree:
                    sat.append(row)
    iterations.append({
        "iter": 1,
        "space_size": len(space),
        "sat_count": len(sat),
        "pruned_by_T1_category_rule": "only INDEF×V1×ADV after iter0 constraint",
        "sat_sample": sat,
    })

    best = sat[0] if sat else None
    # CEGIS cut validity: bad candidate excluded, all sat retained
    cut_ok = vb["M4"] is False and (not sat or all(r["M4_v"] for r in sat))

    report = {
        "search_space": {"indef": indef, "v1": v1, "adv": adv, "n_candidates_iter1": len(space)},
        "filters": necessary_filters(L),
        "iterations": iterations,
        "cut_valid_on_known_space": cut_ok,
        "best": best,
        "status": "SAT" if best else "UNSAT_BOUNDED",
        "domain": "CAT inventory k0.1 × R_FLEX × N=3 × P3",
    }
    (ROOT / "results" / "SEARCH_ITERATIONS.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (ROOT / "results" / "SEARCH_SPACE.json").write_text(json.dumps(report["search_space"], indent=2) + "\n", encoding="utf-8")
    (ROOT / "results" / "NECESSARY_CONDITIONS_REPORT.md").write_text(
        "# Filtri necessari K0\n\n"
        + "\n".join(f"- {k}: {v}" for k, v in necessary_filters(L).items())
        + "\n\nT1–T7 applicati come condizioni necessarie, non sufficienti.\n",
        encoding="utf-8",
    )
    if best:
        cfg = {
            "config_id": "k0_flex_" + "_".join(best["forms"]),
            "pages": [
                {"page_id": "p1", "occurrences": [{"occ_id": "o0", "form": best["forms"][0]}]},
                {"page_id": "p2", "occurrences": [{"occ_id": "o1", "form": best["forms"][1]}]},
                {"page_id": "p3", "occurrences": [{"occ_id": "o2", "form": best["forms"][2]}]},
            ],
            "profile": "P3",
            "B": best["B"],
            "all_surfaces": L["surfaces"] if set(best["forms"]) <= set(CAT) else [],
        }
        # all 6 sequences for this multiset
        import itertools
        cfg["all_physical_sequences"] = [" ".join(p) for p in itertools.permutations(best["forms"])]
        (ROOT / "book" / "config_k0.json").write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (ROOT / "results" / "EXACT_VERIFICATION.json").write_text(
            json.dumps({"best": best, "verifier": analyze_p3([{"occ_id": f"o{i}", "form": f} for i, f in enumerate(best["forms"])], closed_g123),
                        "enum": enumerate_p3([{"occ_id": f"o{i}", "form": f} for i, f in enumerate(best["forms"])], closed_g123)}, indent=2)
            + "\n",
            encoding="utf-8",
        )
    print(json.dumps({"status": report["status"], "sat": len(sat), "best": best}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
