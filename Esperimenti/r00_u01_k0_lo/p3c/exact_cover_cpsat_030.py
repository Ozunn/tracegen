"""Copertura minima esatta via CP-SAT: M_LOWER/UPPER/EXACT (non greedy come lower)."""
from __future__ import annotations

import json
import time
from pathlib import Path

from ortools.sat.python import cp_model

from p3c_core_030 import catalog_stats

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "p3c" / "results"
EDITORIAL = ROOT / "p3c" / "thoughts" / "FORMULATIONS_EDITORIAL_029.jsonl"


def load_active() -> list[tuple[str, ...]]:
    rows = []
    for line in EDITORIAL.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        o = json.loads(line)
        fr = tuple(o.get("forms") or [])
        if len(fr) >= 3 and len(fr) == len(set(fr)):
            rows.append(fr)
    return rows


def exact_hitting_set(cont_sets: list[list[str]], time_limit: float = 60.0) -> dict:
    """Minimo insieme che interseca ogni continuation set (hitting set)."""
    forms = sorted({w for s in cont_sets for w in s})
    if not forms:
        return {"status": "OPTIMAL", "M_EXACT": 0, "witness": [], "log": "empty"}
    idx = {w: i for i, w in enumerate(forms)}
    model = cp_model.CpModel()
    x = [model.NewBoolVar(f"w{i}") for i in range(len(forms))]
    for j, s in enumerate(cont_sets):
        model.Add(sum(x[idx[w]] for w in s) >= 1).WithName(f"cover{j}")
    model.Minimize(sum(x))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit
    solver.parameters.num_search_workers = 4
    t0 = time.perf_counter()
    st = solver.Solve(model)
    elapsed = time.perf_counter() - t0
    smap = {
        cp_model.OPTIMAL: "OPTIMAL",
        cp_model.FEASIBLE: "FEASIBLE",
        cp_model.INFEASIBLE: "INFEASIBLE",
        cp_model.MODEL_INVALID: "MODEL_INVALID",
        cp_model.UNKNOWN: "UNKNOWN",
    }
    status = smap.get(st, str(st))
    witness = []
    m_exact = None
    m_lower = None
    m_upper = None
    if status in {"OPTIMAL", "FEASIBLE"}:
        witness = [forms[i] for i, v in enumerate(x) if solver.Value(v) == 1]
        m_exact = len(witness) if status == "OPTIMAL" else None
        m_upper = len(witness)
        m_lower = int(solver.BestObjectiveBound()) if solver.BestObjectiveBound() < 1e9 else None
        if status == "OPTIMAL":
            m_lower = m_exact
    elif status == "UNKNOWN":
        # bounds se disponibili
        if solver.BestObjectiveBound() < 1e9:
            m_lower = int(solver.BestObjectiveBound())
        # objective value may be absent
    log = {
        "status": status,
        "elapsed_s": round(elapsed, 4),
        "objective": solver.ObjectiveValue() if status in {"OPTIMAL", "FEASIBLE"} else None,
        "best_bound": solver.BestObjectiveBound() if solver.BestObjectiveBound() < 1e9 else None,
        "num_booleans": len(forms),
        "num_sets": len(cont_sets),
        "response_stats": solver.ResponseStats(),
    }
    return {
        "solver_status": status,
        "M_EXACT": m_exact,
        "M_LOWER_BOUND": m_lower,
        "M_UPPER_BOUND": m_upper,
        "INFEASIBLE": status == "INFEASIBLE",
        "UNKNOWN": status == "UNKNOWN",
        "witness": witness,
        "log": log,
    }


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    sentences = load_active()
    st = catalog_stats(sentences)
    # lower trivial: |singletons|
    m_lb_trivial = st["S_n"]
    hit = exact_hitting_set(st["cont_sets"], time_limit=90.0)
    # all-start variant: force witness subset of starts -> expect INFEASIBLE
    starts = set(st["starts"])
    cont_as = []
    infeas_allstart = False
    for s in st["cont_sets"]:
        inter = [w for w in s if w in starts]
        if not inter:
            infeas_allstart = True
            cont_as.append([])  # impossible set
            break
        cont_as.append(inter)
    if infeas_allstart:
        hit_as = {
            "solver_status": "INFEASIBLE",
            "M_EXACT": None,
            "reason": "exists continuation set with empty intersection vs starts",
            "INFEASIBLE": True,
        }
    else:
        hit_as = exact_hitting_set(cont_as, time_limit=30.0)

    report = {
        "catalog": "active_029",
        "stats": {k: st[k] for k in ("L", "D", "starts_n", "S_n", "M_UPPER_BOUND_greedy")},
        "M_LOWER_BOUND_trivial_singletons": m_lb_trivial,
        "greedy_is_upper_not_lower": True,
        "without_all_start": hit,
        "with_all_start": hit_as,
        "NOTE": (
            "M_EXACT ignora all-start (come HiGHS GPT=267 atteso sul 029). "
            "Con all-start: INFEASIBLE a qualsiasi densita."
        ),
        "EDITORIALLY_APPROVED": False,
    }
    (OUT / "EXACT_COVER_030.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "greedy_upper": st["M_UPPER_BOUND_greedy"],
        "singleton_lower": m_lb_trivial,
        "M_EXACT": hit.get("M_EXACT"),
        "status": hit.get("solver_status"),
        "all_start": hit_as.get("solver_status"),
        "witness_n": len(hit.get("witness") or []),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
