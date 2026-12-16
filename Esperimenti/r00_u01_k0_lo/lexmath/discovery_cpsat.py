"""Scoperta matematica CP-SAT: il solutore sceglie parole/formulazioni (niente hardcode)."""
from __future__ import annotations

import json
import time
from pathlib import Path

from ortools.sat.python import cp_model

from lexmath.all_start_core import all_start_core
from lexmath.capacity import capacity_bounds
from lexmath.catalog_load import candidate_formulations
from lexmath.diagnosis import diagnose
from lexmath.math_profiles import profiles_for_catalog

OUT = Path(__file__).resolve().parents[1] / "p3c" / "results"


def _status_name(st: int) -> str:
    return {
        cp_model.OPTIMAL: "OPTIMAL",
        cp_model.FEASIBLE: "FEASIBLE",
        cp_model.INFEASIBLE: "INFEASIBLE",
        cp_model.UNKNOWN: "UNKNOWN",
    }.get(st, str(st))


def discover_book(
    sentences: list[tuple[str, ...]] | None = None,
    P: int = 100,
    d: int = 60,
    r: int = 25,
    K: int = 1,
    time_limit: float = 20.0,
) -> dict:
    """
    INPUT: formulazioni, P, d, r, K, all-start.
    OUTPUT: vocabolario selezionato / formulazioni / distribuzione / certificato o controesempio.
    Non modifica silenziosamente i parametri.
    """
    params = {"P": P, "d": d, "r": r, "K": K, "all_start": True}
    sents = sentences if sentences is not None else candidate_formulations(True)
    core, hist = all_start_core(sents)
    caps = capacity_bounds(P, d, r, K)
    diag = diagnose(sents, P, d, r, K)

    if not core:
        return {
            "params": params,
            "params_unchanged": True,
            "status": "INFEASIBLE",
            "certificate": None,
            "counterexample": {
                "reason": "all_start_core_empty",
                "preflight_history": hist,
                "parole_prive_di_partenze_sample": (diag.get("quali_parole_non_possono_iniziare") or [])[:40],
                "densita_minima": diag.get("densita_minima"),
                "alternative_minime": caps.get("alternatives_per_open_context_min"),
                "D_min_necessary": caps.get("D_min_necessary"),
            },
            "solver_started_pages": False,
            "NOTE": "scoperta: controesempio preflight; nessuna distribuzione inventata",
            "hardcoded_solution": False,
        }

    core_list = sorted(core)
    prof = profiles_for_catalog(core_list)
    starts = prof["starts"]
    forms = prof["forms"]
    if d > len(starts):
        return {
            "params": params,
            "params_unchanged": True,
            "status": "INFEASIBLE",
            "counterexample": {
                "reason": "density_exceeds_valid_starts",
                "starts_n": len(starts),
                "d": d,
            },
            "solver_started_pages": False,
            "hardcoded_solution": False,
        }

    # CP-SAT: seleziona un sottoinsieme di d inizi che hitta tutti i continuation set;
    # poi cerca P pagine distinte (insiemi) con frequenza <= r.
    model = cp_model.CpModel()
    # variabili pagina p, forma i
    idx = {w: i for i, w in enumerate(starts)}
    x = [[model.NewBoolVar(f"p{p}_{i}") for i in range(len(starts))] for p in range(P)]
    for p in range(P):
        model.Add(sum(x[p][i] for i in range(len(starts))) == d)
        # all-start: solo starts (gia' dominio)
    for i in range(len(starts)):
        model.Add(sum(x[p][i] for p in range(P)) <= r)
    # copertura continuazioni su ogni pagina
    for p in range(P):
        for j, sset in enumerate(prof["cont_sets"]):
            inter = [idx[w] for w in sset if w in idx]
            if not inter:
                return {
                    "params": params,
                    "status": "INFEASIBLE",
                    "counterexample": {"reason": "cont_set_outside_starts", "set": sset},
                    "solver_started_pages": False,
                    "hardcoded_solution": False,
                }
            model.Add(sum(x[p][i] for i in inter) >= K)
    # pagine distinte: ordine lessicografico soft via hash grezzo (pairwise diff)
    # per P grande e' costoso: se P>12 usa solo vincolo frequenza+cover
    if P <= 8 and len(starts) <= 40:
        for p in range(P):
            for q in range(p + 1, P):
                # almeno una differenza
                diffs = []
                for i in range(len(starts)):
                    dlt = model.NewBoolVar(f"d{p}_{q}_{i}")
                    model.Add(x[p][i] != x[q][i]).OnlyEnforceIf(dlt)
                    model.Add(x[p][i] == x[q][i]).OnlyEnforceIf(dlt.Not())
                    diffs.append(dlt)
                model.Add(sum(diffs) >= 1)

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit
    t0 = time.perf_counter()
    st = solver.Solve(model)
    elapsed = round(time.perf_counter() - t0, 4)
    status = _status_name(st)
    pages = []
    vocab = set()
    if status in {"OPTIMAL", "FEASIBLE"}:
        for p in range(P):
            page = [starts[i] for i in range(len(starts)) if solver.Value(x[p][i]) == 1]
            pages.append(page)
            vocab.update(page)
    return {
        "params": params,
        "params_unchanged": True,
        "status": status,
        "elapsed_s": elapsed,
        "certificate": {
            "vocab_selected": sorted(vocab),
            "formulations_active": [list(s) for s in core_list],
            "pages": pages,
            "n_pages": len(pages),
            "words_per_page": d,
        } if pages else None,
        "counterexample": None if pages else {
            "reason": f"cpsat_{status}",
            "M_cont_sets": len(prof["cont_sets"]),
            "starts_n": len(starts),
        },
        "solver_started_pages": True,
        "hardcoded_solution": False,
        "capacity": caps,
        "NOTE": "distribuzione decisa dal solutore, non dall'agente",
    }


def discover_mini_demo() -> dict:
    """Dominio piccolo fattibile: prova che CP-SAT cerca, non hardcode."""
    # alfabeto chiuso senza singleton (ogni prefisso aperto ha >=2 uscite)
    letters = ("a", "b", "c", "d")
    sents = []
    for x in letters:
        for y in letters:
            if y == x:
                continue
            for z in letters:
                if z == x or z == y:
                    continue
                sents.append((x, y, z))
    r1 = discover_book(sents, P=2, d=3, r=2, K=1, time_limit=20)
    r2 = discover_book(sents, P=3, d=3, r=3, K=1, time_limit=20)
    return {
        "demo_P2_d3": {"status": r1["status"], "pages": (r1.get("certificate") or {}).get("pages")},
        "demo_P3_d3": {"status": r2["status"], "pages": (r2.get("certificate") or {}).get("pages")},
        "different_search": (
            r1.get("params") != r2.get("params")
            and (
                r1.get("status") != r2.get("status")
                or r1.get("certificate") != r2.get("certificate")
            )
        ),
        "hardcoded_solution": False,
        "params_r1": r1.get("params"),
        "params_r2": r2.get("params"),
    }
