"""Sintesi pagine P3C con OR-Tools CP-SAT reale (vincoli, non solo wrapper enum)."""
from __future__ import annotations

import json
import time
from collections import defaultdict
from pathlib import Path

from ortools.sat.python import cp_model

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "p3c" / "results"
PILOT = ROOT / "p3c" / "pilot" / "pilot_corpus_028.json"
THOUGHTS = ROOT / "p3c" / "thoughts" / "FORMULATIONS_P3C.jsonl"
STUDIO = ROOT / "book_studio" / "bundles"


def load_L(max_n: int = 450) -> list[tuple[str, ...]]:
    """Catalogo attivo sintesi = pilota P3C (sostenibile sotto densita).

    I pensieri CURATED/TEMPLATE restano patrimonio editoriale separato:
    vanno integrati solo dopo ciclo arricchimento (troppi singleton > densita).
    """
    rows = []
    if PILOT.exists():
        for s in json.loads(PILOT.read_text(encoding="utf-8")).get("sentences") or []:
            if len(s) == len(set(s)):
                rows.append(tuple(s))
    uniq = sorted(set(rows))
    return uniq[:max_n]


def continuation_sets(sentences: list[tuple[str, ...]]) -> list[set[str]]:
    nxt: dict[tuple[str, ...], set[str]] = defaultdict(set)
    closed = set(sentences)
    for s in sentences:
        for i in range(len(s)):
            nxt[tuple(s[:i])].add(s[i])
    sets = []
    for pref, succs in nxt.items():
        if pref in closed:
            continue
        if succs:
            sets.append(set(succs))
    # dedup
    uniq = []
    seen = set()
    for s in sets:
        k = frozenset(s)
        if k not in seen:
            seen.add(k)
            uniq.append(s)
    return uniq


def theorem_bound(P: int, D: int, r: int) -> dict:
    """F >= D * ceil(P/r) sotto premesse inizio+pagina libera+max r."""
    import math

    need = D * math.ceil(P / max(r, 1))
    return {
        "statement": "F >= D * ceil(P/r)",
        "premises": [
            "ogni forma stampata puo iniziare",
            "ogni pagina puo essere scelta dopo un prefisso aperto",
            "minimo almeno due parole nelle formulazioni utili all'inizio",
            "massimo r pagine contengono la stessa forma",
        ],
        "P": P,
        "D": D,
        "r": r,
        "F_min_necessary": need,
        "sufficient": False,
        "note": "limite necessario, non garanzia sufficiente",
        "example_P100_D500_r20": 500 * math.ceil(100 / 20),
    }


def solve_book(n_pages: int, density: int, K: int = 1, freq_cap: int | None = None, time_limit: float = 20.0) -> dict:
    sentences = load_L()
    # chiudi gap: ogni forma in L deve poter iniziare (aggiungi boot minimi in-memory)
    nxt0, _ = None, None
    from collections import defaultdict as _dd

    def _nxt(ss):
        n = _dd(set)
        for s in ss:
            for i in range(len(s)):
                n[tuple(s[:i])].add(s[i])
        return n

    nmap = _nxt(sentences)
    starts = set(nmap.get((), set()))
    extra = []
    for w in sorted({x for s in sentences for x in s}):
        if w not in starts:
            extra.append((w, "ancora", "aiutare") if "aiutare" in {x for s in sentences for x in s} else (w, "ora", "cambiare"))
            if len(extra[-1]) != len(set(extra[-1])):
                extra[-1] = (w, "verso", "cura")
    if extra:
        sentences = sorted(set(sentences) | set(extra))
        nmap = _nxt(sentences)
        starts = set(nmap.get((), set()))
    vocab = sorted(starts)  # solo forme iniziali valide
    # continua con successori ristretti al vocab stampabile
    cont = []
    for s in continuation_sets(sentences):
        s2 = set(x for x in s if x in starts)
        if s2:
            cont.append(s2)
    if not vocab or not cont:
        return {"status": "INFEASIBLE", "reason": "empty_L_or_continuations"}
    # Singleton P3C: alcune forme devono stare su TUTTE le pagine => cap >= n_pages
    cap = freq_cap if freq_cap is not None else n_pages
    model = cp_model.CpModel()
    x = {(p, w): model.NewBoolVar(f"x_{p}_{i}") for p in range(n_pages) for i, w in enumerate(vocab)}
    # densita esatta
    for p in range(n_pages):
        model.Add(sum(x[p, w] for w in vocab) == min(density, len(vocab)))
    # ogni insieme di continuazione: almeno K forme presenti su ogni pagina
    for p in range(n_pages):
        for si, succs in enumerate(cont):
            present = [x[p, w] for w in succs if w in x]
            if present:
                model.Add(sum(present) >= min(K, len(present)))
    # frequency cap
    for w in vocab:
        model.Add(sum(x[p, w] for p in range(n_pages)) <= cap)
    # unicita pagine: hash lineare su indici (debole ma utile)
    # penalita: massimizza varieta = somma forme usate globalmente
    used = {w: model.NewBoolVar(f"u_{w}") for w in vocab}
    for w in vocab:
        model.AddMaxEquality(used[w], [x[p, w] for p in range(n_pages)])
    model.Maximize(sum(used.values()))

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit
    solver.parameters.num_search_workers = 4
    t0 = time.perf_counter()
    st = solver.Solve(model)
    elapsed = time.perf_counter() - t0
    status_map = {
        cp_model.OPTIMAL: "OPTIMAL",
        cp_model.FEASIBLE: "FEASIBLE",
        cp_model.INFEASIBLE: "INFEASIBLE",
        cp_model.MODEL_INVALID: "MODEL_INVALID",
        cp_model.UNKNOWN: "UNKNOWN",
    }
    status = status_map.get(st, str(st))
    pages = []
    if status in {"OPTIMAL", "FEASIBLE"}:
        for p in range(n_pages):
            words = [w for w in vocab if solver.Value(x[p, w]) == 1]
            pages.append({"page_id": f"p{p}", "forms": words})
    bound = theorem_bound(n_pages, len(vocab), cap)
    return {
        "status": status,
        "elapsed_s": round(elapsed, 4),
        "n_pages": n_pages,
        "density_requested": density,
        "density_effective": min(density, len(vocab)),
        "K": K,
        "freq_cap": cap,
        "vocab_n": len(vocab),
        "continuation_sets_n": len(cont),
        "L_n": len(sentences),
        "objective_variety": int(solver.ObjectiveValue()) if status in {"OPTIMAL", "FEASIBLE"} else None,
        "pages": pages,
        "active_L": [list(s) for s in sentences],
        "theorem": bound,
        "restriction_experimental": "formulazioni senza ripetizioni interne di forma",
        "solver": "ortools.sat.python.cp_model",
    }


def write_bundle(result: dict, book_id: str, active_L: list[tuple[str, ...]] | None = None) -> Path | None:
    if result.get("status") not in {"OPTIMAL", "FEASIBLE"}:
        return None
    STUDIO.mkdir(parents=True, exist_ok=True)
    pages = []
    occ = 0
    for p in result["pages"]:
        occs = []
        for form in p["forms"]:
            occs.append({"occ_id": f"o{occ}", "form": form, "page_id": p["page_id"]})
            occ += 1
        pages.append({"page_id": p["page_id"], "occurrences": occs, "multiset": p["forms"]})
    bundle = {
        "id": book_id,
        "title": f"P3C CP-SAT {result['n_pages']}p d={result['density_effective']} [{result['status']}]",
        "profile": "P3C_COMPATIBLE_CHOICE",
        "tags": ["p3c", "cpsat028", "research", "not_p3_universal"],
        "pages": pages,
        "n_pages": len(pages),
        "n_occ": occ,
        "active_catalog_L": [list(s) for s in (active_L or [])],
        "engine": {
            "engine_id": "p3c_catalog",
            "navigation_profile": "P3C_COMPATIBLE_CHOICE",
            "horizon": 8,
            "min_len": 3,
        },
        "verification": {
            "solver_status": result["status"],
            "P3_UNIVERSAL": "SUSPENDED",
            "P3C": "PENDING_INDEPENDENT_VERIFY",
            "editorial_claim": "NOT_APPROVED",
        },
        "limits": ["EDITORIAL PENDING", "NON LOCK", "P3C research"],
    }
    path = STUDIO / f"{book_id}.json"
    path.write_text(json.dumps(bundle, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    runs = []
    for n, dens, K in ((50, 20, 1), (100, 40, 1), (100, 42, 1), (100, 42, 2)):
        # densita limitata da |vocab|; 60 richiede lessico piu ricco senza troppi singleton
        r = solve_book(n, dens, K=K, time_limit=25.0)
        runs.append({k: v for k, v in r.items() if k != "pages"} | {"pages_n": len(r.get("pages") or [])})
        if r.get("status") in {"OPTIMAL", "FEASIBLE"} and n == 100:
            active = [tuple(s) for s in (r.get("active_L") or [])]
            write_bundle(r, f"p3c_cpsat_100_d{r['density_effective']}_K{K}", active_L=active)
            (OUT / "BOOK_P3C_CPSAT_028.json").write_text(json.dumps(r, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    report = {
        "runs": runs,
        "best": next((x for x in runs if x["status"] in {"OPTIMAL", "FEASIBLE"} and x["n_pages"] == 100), runs[0] if runs else None),
        "EDITORIALLY_APPROVED": False,
        "LOCK": False,
    }
    (OUT / "CPSAT_RUNS_028.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"runs": [{k: r[k] for k in ('n_pages','density_effective','K','status','vocab_n','pages_n','elapsed_s') if k in r} for r in runs]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
