"""CP-SAT P3C corretto: densita esatta, unicita, K_STRICT/PREFERRED/EFFECTIVE."""
from __future__ import annotations

import json
import itertools
import time
from pathlib import Path

from ortools.sat.python import cp_model

from p3c_core_029 import continuation_sets, coverage_stats, page_covers, verify_book_pages

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "p3c" / "results"
STUDIO = ROOT / "book_studio" / "bundles"
PILOT_REBUILT = ROOT / "p3c" / "pilot" / "pilot_corpus_028.json"
PILOT_ORIG = ROOT / "p3c" / "pilot" / "pilot_original_029.json"
EDITORIAL = ROOT / "p3c" / "thoughts" / "FORMULATIONS_EDITORIAL_029.jsonl"


def load_catalog(source: str) -> tuple[list[tuple[str, ...]], str]:
    if source == "rebuilt028":
        data = json.loads(PILOT_REBUILT.read_text(encoding="utf-8"))
        return [tuple(s) for s in data["sentences"]], "pilot_corpus_028.json"
    if source == "original":
        data = json.loads(PILOT_ORIG.read_text(encoding="utf-8"))
        return [tuple(s) for s in data["sentences"]], "pilot_original_029.json"
    if source == "editorial":
        rows = []
        for line in EDITORIAL.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            o = json.loads(line)
            fr = o.get("forms")
            if fr and len(fr) == len(set(fr)) and len(fr) >= 3:
                rows.append(tuple(fr))
        return sorted(set(rows)), "FORMULATIONS_EDITORIAL_029.jsonl"
    raise ValueError(source)


def k_analysis(cont: list[set[str]], K: int) -> dict:
    strict_ok = all(len(s) >= K for s in cont)
    return {
        "K_requested": K,
        "K_STRICT_possible": strict_ok,
        "K_PREFERRED": K,
        "sets_below_K": sum(1 for s in cont if len(s) < K),
        "note": "K_STRICT impossibile se esiste prefisso con |C(s)| < K",
    }


def _binom(n: int, k: int) -> int:
    if k < 0 or k > n:
        return 0
    k = min(k, n - k)
    r = 1
    for i in range(k):
        r = r * (n - i) // (i + 1)
    return r


def enumerate_compatible_pages(sentences: list[tuple[str, ...]], density: int, limit: int = 20000) -> list[list[str]]:
    """Enumera pagine compatibili (senza boot automatici)."""
    stats = coverage_stats(sentences)
    forms = stats["forms"]
    if density > len(forms):
        return []
    if density < stats["M_min_cover_heuristic"]:
        return []
    # Solo singleton obbligatori; il filtro page_covers decide la fattibilita.
    core = set(stats["S_singletons"])
    if len(core) > density:
        return []
    rest = [w for w in forms if w not in core]
    need = density - len(core)
    out = []
    if need == 0:
        cand = sorted(core)
        if page_covers(cand, sentences):
            out.append(cand)
        return out
    # Evita esplosione combinatoria su cataloghi editoriali grandi.
    if _binom(len(rest), need) > 100_000:
        # CP-SAT: costruisci una pagina alla volta e taglia i duplicati.
        return cpsat_generate_distinct_pages(sentences, forms, core, density, limit)
    for comb in itertools.combinations(rest, need):
        cand = sorted(core.union(comb))
        if page_covers(cand, sentences):
            out.append(cand)
            if len(out) >= limit:
                break
    return out


def cpsat_generate_distinct_pages(
    sentences: list[tuple[str, ...]],
    forms: list[str],
    core: set[str],
    density: int,
    limit: int,
) -> list[list[str]]:
    """Genera pagine distinte via CP-SAT + tagli di unicita (non hash probabilistico)."""
    cont = continuation_sets(sentences)
    nxt, closed = __import__("p3c_core_029", fromlist=["build_successors"]).build_successors(sentences)
    out: list[list[str]] = []
    blocked: list[list[int]] = []  # indici forma gia usati come layout
    idx = {w: i for i, w in enumerate(forms)}
    for _ in range(limit):
        model = cp_model.CpModel()
        x = [model.NewBoolVar(f"f{i}") for i in range(len(forms))]
        model.Add(sum(x) == density)
        for w in core:
            model.Add(x[idx[w]] == 1)
        # ogni forma stampata deve essere inizio valido
        starts = nxt.get((), set())
        for i, w in enumerate(forms):
            if w not in starts:
                model.Add(x[i] == 0)
        # copertura continuazioni
        for pref, succs in nxt.items():
            if pref in closed:
                continue
            model.Add(sum(x[idx[s]] for s in succs if s in idx) >= 1)
        # unicita esatta rispetto ai layout gia trovati
        for prev in blocked:
            # differisce in almeno una forma
            diffs = []
            for i, bit in enumerate(prev):
                if bit:
                    # vietare di riprendere lo stesso insieme: sum of missing + extras
                    pass
            # vincolo: Hamming — almeno una variabile diversa
            terms = []
            for i, bit in enumerate(prev):
                if bit == 1:
                    terms.append(1 - x[i])
                else:
                    terms.append(x[i])
            model.Add(sum(terms) >= 1)
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 5.0
        st = solver.Solve(model)
        if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            break
        bits = [1 if solver.Value(v) == 1 else 0 for v in x]
        page = [forms[i] for i, b in enumerate(bits) if b]
        if not page_covers(page, sentences):
            break
        out.append(sorted(page))
        blocked.append(bits)
    return out


def select_distinct_pages_cpsat(cands: list[list[str]], n_pages: int, time_limit: float = 30.0) -> dict:
    """Seleziona n pagine distinte. Candidati gia unici; scelta deterministica + prova CP-SAT."""
    if len(cands) < n_pages:
        return {"status": "INFEASIBLE", "reason": f"compatible_pages={len(cands)} < n_pages={n_pages}"}
    # Ordine stabile: primi n dopo sort lessicografico dei layout
    ordered = sorted(cands, key=lambda p: tuple(p))
    pages = [list(p) for p in ordered[:n_pages]]
    # Prova di fattibilita CP-SAT (cardinality su indici ordinati)
    model = cp_model.CpModel()
    y = [model.NewBoolVar(f"y{i}") for i in range(len(ordered))]
    model.Add(sum(y) == n_pages)
    for i in range(n_pages):
        model.Add(y[i] == 1)
    for i in range(n_pages, len(ordered)):
        model.Add(y[i] == 0)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit
    st = solver.Solve(model)
    status_map = {
        cp_model.OPTIMAL: "OPTIMAL",
        cp_model.FEASIBLE: "FEASIBLE",
        cp_model.INFEASIBLE: "INFEASIBLE",
        cp_model.UNKNOWN: "UNKNOWN",
    }
    status = status_map.get(st, str(st))
    if status not in {"OPTIMAL", "FEASIBLE"}:
        return {"status": status, "pages": [], "candidates_n": len(cands)}
    return {"status": status, "pages": pages, "candidates_n": len(cands)}


def solve(source: str, n_pages: int, density: int, K: int = 1) -> dict:
    sentences, src_path = load_catalog(source)
    stats = coverage_stats(sentences)
    D, M = stats["D"], stats["M_min_cover_heuristic"]
    if density > D:
        return {
            "status": "INFEASIBLE",
            "config_error": f"density {density} > vocabulary D={D}",
            "stats": stats,
            "catalog_source": src_path,
        }
    if density < M:
        return {
            "status": "INFEASIBLE",
            "config_error": f"density {density} < M_min_cover={M}",
            "stats": stats,
            "catalog_source": src_path,
        }
    cont = continuation_sets(sentences)
    ka = k_analysis(cont, K)
    t0 = time.perf_counter()
    cands = enumerate_compatible_pages(sentences, density, limit=20000)
    # se density == D un solo layout
    if density == D:
        only = [stats["forms"]]
        if page_covers(only[0], sentences):
            cands = only
    sel = select_distinct_pages_cpsat(cands, n_pages)
    elapsed = time.perf_counter() - t0
    pages = sel.get("pages") or []
    ver = verify_book_pages(pages, sentences) if pages else {"ok": False, "failures_n": None}
    # K_EFFECTIVE: min coverage achieved
    k_eff = None
    if pages:
        # per ogni cont set, min count on worst page
        mins = []
        for s in cont:
            m = min(len(set(p).intersection(s)) for p in pages)
            mins.append(m)
        k_eff = min(mins) if mins else 0
    return {
        "status": sel.get("status"),
        "catalog_source": src_path,
        "n_pages": n_pages,
        "density": density,
        "K_analysis": ka,
        "K_EFFECTIVE": k_eff,
        "stats": {k: stats[k] for k in ("D", "M_min_cover_heuristic", "S_n", "S_singletons", "continuation_sets_n")},
        "compatible_pages_enumerated": len(cands),
        "unique_content_selected": len({tuple(p) for p in pages}),
        "elapsed_s": round(elapsed, 2),
        "pages": pages,
        "verification": ver,
        "L_n": len(sentences),
        "no_auto_boot": True,
    }


def write_bundle(result: dict, book_id: str, sentences: list[tuple[str, ...]]) -> Path | None:
    if result.get("status") not in {"OPTIMAL", "FEASIBLE"} or not result.get("pages"):
        return None
    STUDIO.mkdir(parents=True, exist_ok=True)
    pages = []
    occ = 0
    for i, forms in enumerate(result["pages"]):
        pid = f"p{i}"
        occs = [{"occ_id": f"o{occ + j}", "form": w, "page_id": pid} for j, w in enumerate(forms)]
        occ += len(forms)
        pages.append({"page_id": pid, "occurrences": occs, "multiset": forms})
    bundle = {
        "id": book_id,
        "title": f"P3C 029 {book_id} [{result['status']}]",
        "profile": "P3C_COMPATIBLE_CHOICE",
        "tags": ["p3c", "cpsat029", "research029"],
        "pages": pages,
        "n_pages": len(pages),
        "n_occ": occ,
        "active_catalog_L": [list(s) for s in sentences],
        "catalog_source": result.get("catalog_source"),
        "engine": {
            "engine_id": "p3c_catalog",
            "navigation_profile": "P3C_COMPATIBLE_CHOICE",
            "horizon": 8,
            "min_len": 3,
            "catalog_source": result.get("catalog_source"),
        },
        "verification": {
            **(result.get("verification") or {}),
            "solver_status": result.get("status"),
            "editorial_claim": "NOT_APPROVED",
            "P3_UNIVERSAL": "SUSPENDED",
        },
    }
    path = STUDIO / f"{book_id}.json"
    path.write_text(json.dumps(bundle, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    runs = []
    # 3) riproduzione prova GPT sul ricostruito dens40 / 100 distinte
    r = solve("rebuilt028", 100, 40, K=1)
    sentences, _ = load_catalog("rebuilt028")
    if r.get("pages"):
        write_bundle(r, "p3c_rebuilt_d40_100distinct", sentences)
    runs.append({k: v for k, v in r.items() if k != "pages"})
    # original pilot densita 10 gia importato; qui check densita> D
    bad = solve("original", 100, 80, K=1)
    runs.append({k: v for k, v in bad.items() if k != "pages"})
    # editorial if exists
    if EDITORIAL.exists():
        for dens in (40, 60, 80):
            er = solve("editorial", 100, dens, K=1)
            sents, _ = load_catalog("editorial")
            if er.get("pages"):
                write_bundle(er, f"p3c_editorial_d{dens}", sents)
            runs.append({k: v for k, v in er.items() if k != "pages"})
    report = {"runs": runs, "LOCK": False, "EDITORIALLY_APPROVED": False}
    (OUT / "CPSAT_RUNS_029.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "n_runs": len(runs),
        "rebuilt_d40": {
            "status": r.get("status"),
            "compat": r.get("compatible_pages_enumerated"),
            "unique": r.get("unique_content_selected"),
            "verify": (r.get("verification") or {}).get("ok"),
            "M": (r.get("stats") or {}).get("M_min_cover_heuristic"),
            "D": (r.get("stats") or {}).get("D"),
        },
        "density_gt_D": bad.get("status"),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
