"""Sintesi congiunta: LIBRERIA / CANDIDATI / CATALOGO ATTIVO (CP-SAT, no solo enum)."""
from __future__ import annotations

import json
from pathlib import Path

from ortools.sat.python import cp_model

from exact_cover_cpsat_030 import exact_hitting_set, load_active
from p3c_core_030 import catalog_stats

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "p3c" / "results"
TH = ROOT / "p3c" / "thoughts"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    # EDITORIAL_LIBRARY = tutti i 100 pensieri
    library = [
        json.loads(x) for x in (TH / "THOUGHTS_EDITORIAL_029.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()
    ]
    # CANDIDATE_CATALOG = formulazioni senza doppioni interni
    candidates = load_active()
    st = catalog_stats(candidates)
    hit = exact_hitting_set(st["cont_sets"], time_limit=30.0)

    # Selezione y[t]: massimizza formulazioni sotto vincolo |hitting| con soli starts (all-start)
    # Dimostra INFEASIBLE se si forzano y a coprire tutti i cont set usando solo starts
    forms = st["forms"]
    starts = set(st["starts"])
    idx = {w: i for i, w in enumerate(forms)}
    model = cp_model.CpModel()
    y = [model.NewBoolVar(f"y{t}") for t in range(len(candidates))]
    # z-like: forma usata da almeno una y
    use = [model.NewBoolVar(f"u{i}") for i in range(len(forms))]
    for i, w in enumerate(forms):
        producing = [y[t] for t, s in enumerate(candidates) if w in s]
        if producing:
            model.AddMaxEquality(use[i], producing)
        else:
            model.Add(use[i] == 0)
    # copertura: ogni cont set intersecato da forme usate
    for j, sset in enumerate(st["cont_sets"]):
        model.Add(sum(use[idx[w]] for w in sset) >= 1)
    # all-start: ogni forma usata deve essere start
    for i, w in enumerate(forms):
        if w not in starts:
            model.Add(use[i] == 0)
    model.Maximize(sum(y))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 20
    stv = solver.Solve(model)
    smap = {cp_model.OPTIMAL: "OPTIMAL", cp_model.FEASIBLE: "FEASIBLE", cp_model.INFEASIBLE: "INFEASIBLE", cp_model.UNKNOWN: "UNKNOWN"}
    status = smap.get(stv, str(stv))

    report = {
        "EDITORIAL_LIBRARY_n": len(library),
        "CANDIDATE_CATALOG_n": len(candidates),
        "ACTIVE_BOOK_CATALOG": "derived_by_y_when_feasible",
        "layers": ["EDITORIAL_LIBRARY", "CANDIDATE_CATALOG", "ACTIVE_BOOK_CATALOG"],
        "A_all_start_joint_select": {
            "status": status,
            "note": "y[t] + use[w] + cover cont sets + use subset starts",
        },
        "B_natural_start_M_EXACT": hit.get("M_EXACT"),
        "product_target": {"pages": 100, "density": 60, "occ": 6000},
        "B_vs_density_60": {
            "M_EXACT": hit.get("M_EXACT"),
            "feasible_single_page_if_density_ge_M": (
                hit.get("M_EXACT") is not None and hit["M_EXACT"] <= 60
            ),
            "verdict": "INFEASIBLE_AT_DENSITY_60" if (hit.get("M_EXACT") or 0) > 60 else "OPEN",
        },
        "C_D_window": "requires ZIP Tracegen_prova_finestre_030",
        "LOCK": False,
        "EDITORIALLY_APPROVED": False,
        "P3C_STRICT": False,
    }
    (OUT / "JOINT_SYNTHESIS_030.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "library": len(library),
        "candidates": len(candidates),
        "A": status,
        "B_M": hit.get("M_EXACT"),
        "B_d60": report["B_vs_density_60"]["verdict"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
