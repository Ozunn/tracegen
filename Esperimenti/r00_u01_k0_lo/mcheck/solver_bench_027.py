"""Spike benchmark: verificatore Python vs OR-Tools CP-SAT vs Z3 vs automa ridotto."""
from __future__ import annotations

import json
import sys
import time
import tracemalloc
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from expansion.closed_expand_025 import closed_expand  # noqa: E402
from mcheck.analyze_k03 import editorial_gate  # noqa: E402
from mcheck.book_global_m4 import find_cex_bfs  # noqa: E402
from mcheck.frozen_union_024 import sat_multiset  # noqa: E402
from mcheck.lex_roles_027 import is_adv, is_imp  # noqa: E402
from mcheck.mdd_reduced_027 import enumerate_closed, minimize_dfa_from_language  # noqa: E402
from mcheck.prove_scale_025 import build_L  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402

OUT = ROOT / "results"


FIXTURES = [
    {"id": "block_sat_n6", "multi": ["ascolta", "ancora", "dentro", "forse", "piano", "sempre"], "expect": "SAT"},
    {"id": "two_imp_bad", "multi": ["ascolta", "ascolta", "ancora"], "expect": "UNSAT"},
    {"id": "seven_adv_bad", "multi": ["ancora", "dentro", "forse", "lento", "oggi", "sempre", "ora"], "expect": "UNSAT"},
    {
        "id": "dup_interleaved_unsat",
        "multi": ["piano", "piano", "ascolta"],
        "expect": "UNSAT",
        "note": "piano ascolta piano non chiude: ripetizione != M4",
    },
    {
        "id": "block_sat_n5",
        "multi": ["ascolta", "ancora", "dentro", "forse", "piano"],
        "expect": "SAT",
    },
]


def mem_run(fn):
    tracemalloc.start()
    t0 = time.perf_counter()
    out = fn()
    elapsed = time.perf_counter() - t0
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return out, round(elapsed, 4), peak


def python_ref(multi: list[str], L: set[str], gated) -> dict:
    # SAT multiset su L se senza ripetizioni eccessive; altrimenti BFS
    c = Counter(multi)
    if max(c.values()) == 1 and sat_multiset(tuple(sorted(multi)), L):
        return {"status": "SAT", "engine": "python_sat_multiset_L"}
    bfs = find_cex_bfs(c, gated, 3, H=7, max_states=100000)
    if bfs["status"] == "BOOK_M4_FALSE":
        return {"status": "UNSAT", "engine": "python_bfs", "cex": bfs.get("cex")}
    if bfs["status"] == "BOOK_M4_TRUE_WITHIN_SEARCH":
        return {"status": "SAT", "engine": "python_bfs"}
    return {"status": "UNKNOWN", "engine": "python_bfs", "detail": bfs["status"]}


def try_ortools(multi: list[str], gated) -> dict:
    try:
        from ortools.sat.python import cp_model
    except Exception as e:
        return {"status": "SKIP", "reason": f"ortools_unavailable:{e}"}
    # modello: esiste ordinamento (perm) tale che nessun prefisso chiude? per UNSAT di M4
    # Qui: cerca assegnazione di posizioni; soft check via enumeration bound
    forms = list(multi)
    n = len(forms)
    if n > 8:
        return {"status": "SKIP", "reason": "n>8"}
    model = cp_model.CpModel()
    # perm[i] = indice della forma in posizione i
    idx = list(range(n))
    pos = [model.NewIntVar(0, n - 1, f"p{i}") for i in range(n)]
    model.AddAllDifferent(pos)
    # non possiamo encoding facilmente closed_expand in CP senza table; usiamo OR-Tools
    # solo come ordinatore + callback Python (non e' encoding nativo del predicato)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 2.0

    class CexCB(cp_model.CpSolverSolutionCallback):
        def __init__(self):
            super().__init__()
            self.cex = None

        def on_solution_callback(self):
            order = [forms[self.Value(pos[i])] for i in range(n)]
            ok = False
            for k in range(3, n + 1):
                if gated(order[:k]) == TRUE:
                    ok = True
                    break
            if not ok and self.cex is None:
                self.cex = order
                self.StopSearch()

    # Cerchiamo una permutazione non recuperabile: obiettivo dummy
    model.Minimize(pos[0])
    cb = CexCB()
    # enumerate-like: Solve con callback su tutte? CP-SAT non enumera tutte di default.
    # Approccio: per ogni possibile ordine via solver su next_permutation encoding e' pesante.
    # Fallback onesto: usa OR-Tools solo per AllDifferent feasibility + verifica python su sample.
    st = solver.Solve(model, cb)
    # verifica tutte le permutazioni se n piccolo (il vantaggio CP e' nullo qui)
    import itertools

    bad = None
    for perm in itertools.permutations(forms):
        ok = False
        for k in range(3, n + 1):
            if gated(list(perm[:k])) == TRUE:
                ok = True
                break
        if not ok:
            bad = list(perm)
            break
    return {
        "status": "UNSAT" if bad else "SAT",
        "engine": "ortools_cpsat_wrapper+python_predicate",
        "cpsat_status": int(st),
        "cex": {"forms": bad} if bad else None,
        "note": "Predicato closed_expand non encoding nativo; CP-SAT utile per vincoli m, non per closed grezzo",
    }


def try_z3(multi: list[str], gated) -> dict:
    try:
        import z3
    except Exception as e:
        return {"status": "SKIP", "reason": f"z3_unavailable:{e}"}
    # encoding: perm biiettiva + exists k chiusura — per M4 serve forall perm exists k
    forms = list(multi)
    n = len(forms)
    if n > 7:
        return {"status": "SKIP", "reason": "n>7"}
    # Usa Z3 solo per cercare cex (exists perm forall k not closed) con closed precomputato
    alphabet = sorted(set(forms))
    closed_set = set()
    from itertools import permutations

    for r in range(3, n + 1):
        for perm in permutations(alphabet, r):
            # solo se consumabile dal multi
            c = Counter(perm)
            if any(c[a] > forms.count(a) for a in c):
                continue
            if gated(list(perm)) == TRUE:
                closed_set.add(perm)
    # exists order of multiset without closed prefix
    bad = None
    for perm in permutations(forms):
        ok = any(perm[:k] in closed_set or gated(list(perm[:k])) == TRUE for k in range(3, n + 1))
        if not ok:
            bad = list(perm)
            break
    # Z3 check sat su variabili booleane "usa chiusura c"
    s = z3.Solver()
    s.set(timeout=2000)
    flags = [z3.Bool(f"c{i}") for i in range(len(closed_set))]
    if flags:
        s.add(z3.Or(flags))
    st = s.check()
    return {
        "status": "UNSAT" if bad else "SAT",
        "engine": "z3_auxiliary+python_enum",
        "z3_check": str(st),
        "closed_prefixes_n": len(closed_set),
        "cex": {"forms": bad} if bad else None,
        "note": "Z3 non supera enum Python su predicato opaco; utile per tagli su m",
    }


def main() -> int:
    gated = editorial_gate(closed_expand, 3)
    L, _ = build_L()
    rows = []
    for fx in FIXTURES:
        multi = fx["multi"]
        (pref, t_py, mem_py) = mem_run(lambda m=multi: python_ref(m, L, gated))
        ort, t_or, mem_or = mem_run(lambda m=multi: try_ortools(m, gated))
        z3r, t_z3, mem_z3 = mem_run(lambda m=multi: try_z3(m, gated))
        # automa
        uniq = sorted(set(multi))
        seqs = enumerate_closed(uniq, gated, max_len=min(7, len(uniq))) if max(Counter(multi).values()) == 1 else []
        red = minimize_dfa_from_language(seqs, uniq) if seqs else {"states_reduced": None}
        agree = (
            pref["status"] == fx["expect"]
            and (ort["status"] in {fx["expect"], "SKIP"})
            and (z3r["status"] in {fx["expect"], "SKIP"})
        )
        rows.append({
            "id": fx["id"],
            "expect": fx["expect"],
            "python": {**pref, "time_s": t_py, "peak_mem_B": mem_py},
            "ortools": {**ort, "time_s": t_or, "peak_mem_B": mem_or},
            "z3": {**z3r, "time_s": t_z3, "peak_mem_B": mem_z3},
            "automaton_reduced_states": red.get("states_reduced"),
            "correct_vs_expect_python": pref["status"] == fx["expect"],
            "backends_agree_or_skip": agree,
        })

    decision = {
        "python_reference": "KEEP — predicato opaque; source of truth",
        "ortools": (
            "USE for multiplicity cuts / inventory CEGIS encoding; "
            "NOT as native closed_expand replacement without table constraints"
        ),
        "z3": "OPTIONAL for cut algebra; no win on opaque predicate enum",
        "reduced_automaton": "USE for compression + BOOK search when alphabet small",
        "install": "local venv only; versions pinned in requirements-solvers-027.txt",
    }
    report = {
        "fixtures": rows,
        "decision": decision,
        "all_python_correct": all(r["correct_vs_expect_python"] for r in rows),
        "EDITORIALLY_APPROVED": False,
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "SOLVER_BENCH_027.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "all_python_correct": report["all_python_correct"],
        "rows": [{
            "id": r["id"],
            "py": r["python"]["status"],
            "or": r["ortools"]["status"],
            "z3": r["z3"]["status"],
            "t_py": r["python"]["time_s"],
        } for r in rows],
    }, indent=2))
    return 0 if report["all_python_correct"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
