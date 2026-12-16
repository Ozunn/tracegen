"""Sintesi congiunta CP-SAT con all-start obbligatorio (dominio: no doppioni interni)."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from ortools.sat.python import cp_model

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "p3c"))
OUT = ROOT / "p3c" / "results"

from lexmath.all_start_core import all_start_core  # noqa: E402
from lexmath.catalog_load import candidate_formulations  # noqa: E402
from lexmath.math_profiles import profiles_for_catalog  # noqa: E402
from exact_cover_cpsat_030 import exact_hitting_set  # noqa: E402



def solve_scenario(P: int, d: int, r: int) -> dict:
    sentences = candidate_formulations(True)
    core, hist = all_start_core(sentences)
    if not core:
        return {
            "P": P, "d": d, "r": r,
            "status": "INFEASIBLE",
            "reason": "all_start_core_empty",
            "preflight_history_tail": hist[-1] if hist else None,
            "NOTE": "solutore pagine non avviato: preflight fallito",
        }
    # se nucleo non vuoto, hitting set su cont del nucleo
    prof = profiles_for_catalog(sorted(core))
    hit = exact_hitting_set(prof["cont_sets"], time_limit=30.0)
    M = hit.get("M_EXACT")
    if M is not None and d < M:
        return {
            "P": P, "d": d, "r": r,
            "status": "INFEASIBLE",
            "reason": f"density {d} < M_EXACT {M}",
            "M_EXACT": M,
            "solver": "not_started",
        }
    if M is not None and M > len(prof["starts"]):
        return {
            "P": P, "d": d, "r": r,
            "status": "INFEASIBLE",
            "reason": "M_EXACT exceeds number of valid starts under all-start",
            "M_EXACT": M,
            "starts_n": len(prof["starts"]),
        }
    # modello minimo: esistenza di un insieme di d inizi che hitta tutti i cont set
    starts = prof["starts"]
    idx = {w: i for i, w in enumerate(starts)}
    model = cp_model.CpModel()
    x = [model.NewBoolVar(f"s{i}") for i in range(len(starts))]
    model.Add(sum(x) == d)
    for j, sset in enumerate(prof["cont_sets"]):
        inter = [idx[w] for w in sset if w in idx]
        if not inter:
            return {
                "P": P, "d": d, "r": r,
                "status": "INFEASIBLE",
                "reason": "continuation_set_outside_starts",
                "set": sset,
            }
        model.Add(sum(x[i] for i in inter) >= 1)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 20
    t0 = time.perf_counter()
    st = solver.Solve(model)
    smap = {
        cp_model.OPTIMAL: "OPTIMAL",
        cp_model.FEASIBLE: "FEASIBLE",
        cp_model.INFEASIBLE: "INFEASIBLE",
        cp_model.UNKNOWN: "UNKNOWN",
    }
    status = smap.get(st, str(st))
    page = [starts[i] for i, v in enumerate(x) if status in {"OPTIMAL", "FEASIBLE"} and solver.Value(v) == 1]
    return {
        "P": P, "d": d, "r": r,
        "status": status,
        "elapsed_s": round(time.perf_counter() - t0, 4),
        "M_EXACT": M,
        "one_page_witness": page if status in {"OPTIMAL", "FEASIBLE"} else [],
        "NOTE": "esistenza di UNA pagina all-start+cover; libro P pagine richiede unicita'/freq (non ancora)",
        "ALL_START_REQUIREMENT": True,
    }


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    runs = []
    for P in (50, 100, 200):
        for d in (40, 60, 80):
            runs.append(solve_scenario(P, d, 25))
    report = {
        "domain": "no_internal_form_duplicates",
        "runs": runs,
        "primary_target": next(r for r in runs if r["P"] == 100 and r["d"] == 60),
        "LOCK": False,
        "EDITORIALLY_APPROVED": False,
        "P3C_WINDOW_NOT_ADOPTED": True,
    }
    (OUT / "JOINT_ALLSTART_030REVB.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "n_runs": len(runs),
        "primary": report["primary_target"]["status"],
        "reason": report["primary_target"].get("reason"),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
