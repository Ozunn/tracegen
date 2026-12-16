"""Espansione incrementale S01 — non altera la famiglia originale FS."""
from __future__ import annotations

import json
import time
from itertools import product as iproduct
from pathlib import Path
from typing import Any

from symbolic import family_spec as FS
from symbolic.candidate_search import cross_check_with_family, search_all_roles
from symbolic.combinatorics import cartesian, subsets
from symbolic.preflight import preflight_book, preflight_symbol
from symbolic.verify_trace import verify_trace

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "symbolic" / "out"
ORDER = list(FS.SYMBOLS)

# Preferenze editoriali documentate (ranking, non hardcode del gate)
_PREF = {
    "square": ("ascolti", "trovi", "custodisci", "ricordi", "segui", "apri"),
    "triangle": ("lentamente", "pienamente", "sinceramente", "fortemente"),
    "rhombus": ("profonde", "antiche", "silenziose", "segrete", "aperte", "vive"),
    "circle": ("ferite", "tracce", "memorie", "parole", "soglie", "radici"),
}


def _pick_auto(candidates: list[dict], symbol: str) -> tuple[dict | None, str]:
    forms = {c["form"]: c for c in candidates}
    for pref in _PREF.get(symbol) or []:
        if pref in forms and not forms[pref].get("unusual"):
            return forms[pref], "ranked_preference_from_auto_pool"
    for c in candidates:
        if not c.get("unusual"):
            return c, "first_verified_non_unusual"
    if candidates:
        return candidates[0], "first_verified_fallback"
    return None, "none"


def propose_expansion(max_new_per_role: int = 1) -> dict[str, Any]:
    t0 = time.perf_counter()
    search = search_all_roles(exclude_original=True, max_keep=40)
    proposed: dict[str, list[dict]] = {}
    editorial_notes = []
    for sym in ORDER:
        cands = search["roles"][sym]["candidates"]
        chosen = []
        used = set()
        for _ in range(max_new_per_role):
            pool = [c for c in cands if c["form"] not in used]
            pick, how = _pick_auto(pool, sym)
            if not pick:
                break
            cross = cross_check_with_family(sym, pick["form"], FS.LEXICA)
            item = {
                **pick,
                "selection": how,
                "cross_check": cross,
                "auto_discovered": True,
                "editorial_human": "UNKNOWN",
            }
            chosen.append(item)
            used.add(pick["form"])
            editorial_notes.append(
                f"{sym}:{pick['form']} selection={how} cross_ok={cross.get('compatible')}"
            )
        proposed[sym] = chosen
    expanded = {s: list(FS.LEXICA[s]) + [c["form"] for c in proposed[s]] for s in ORDER}
    return {
        "search_metrics": {s: search["roles"][s]["metrics"] for s in ORDER},
        "proposed": proposed,
        "expanded_lexica": expanded,
        "original_lexica": dict(FS.LEXICA),
        "editorial_notes": editorial_notes,
        "seconds": round(time.perf_counter() - t0, 3),
        "note": "FS.LEXICA non modificato; selezione da pool Morph-it verificato",
    }


def verify_lexica_product(
    lexica: dict[str, list[str]],
    *,
    max_product: int = 400,
    label: str = "exp",
) -> dict[str, Any]:
    sizes = [len(lexica[s]) for s in ORDER]
    est = 1
    for n in sizes:
        est *= n
    family = {"symbols": ORDER, "lexica": lexica, "lock": FS.LOCK}
    if est == 0:
        return {"ok": False, "reason": "empty_product", "product_n": 0}
    if est > max_product:
        return {
            "ok": False,
            "reason": "BLOCKED",
            "product_n": est,
            "verification_mode": "BLOCKED",
            "note": "prodotto oltre limite; non PASS",
        }
    product = list(cartesian([lexica[s] for s in ORDER]))
    traces = [verify_trace(list(t), list(ORDER), family=family) for t in product]
    n_pass = sum(1 for t in traces if t["overall_machine"] == "PASS_MACHINE")
    n_fail = sum(1 for t in traces if t["overall_machine"] == "FAIL")
    fails = [
        {
            "surface": t.get("surface"),
            "schema": (t.get("schema_lock") or {}).get("status"),
            "morph": (t.get("morphosyntax") or {}).get("status"),
        }
        for t in traces
        if t["overall_machine"] == "FAIL"
    ][:20]
    return {
        "label": label,
        "ok": n_fail == 0 and n_pass == len(traces),
        "product_n": len(product),
        "pass": n_pass,
        "fail": n_fail,
        "verification_mode": "FULL",
        "counterexamples": fails,
        "sizes": {s: len(lexica[s]) for s in ORDER},
    }


def micro_gate_s01(*, d: int = 2, r_max: int = 3) -> dict[str, Any]:
    """
    Target: 4 forme/simbolo, d=2, tutti C(4,2)=6 sottoinsiemi, 24 pagine,
    48 occ, freq=3, 256 tuple, 20736 percorsi teorici.
    """
    prop = propose_expansion(max_new_per_role=1)
    lex = prop["expanded_lexica"]
    # serve esattamente 4 per simbolo
    gate_ok_size = all(len(lex[s]) == 4 for s in ORDER)
    missing = [s for s in ORDER if len(lex[s]) < 4]
    pages_forms: dict[str, list[list[str]]] = {}
    pre_reports = {}
    for s in ORDER:
        vocab = lex[s]
        pages = [list(x) for x in subsets(vocab, d)] if len(vocab) >= d else []
        pages_forms[s] = pages
        pre_reports[s] = preflight_symbol(vocab, pages, d=d, r_max=r_max)
    product_n = 1
    for s in ORDER:
        product_n *= len(lex[s])
    pre = preflight_book(pre_reports, product_n)
    # verifica prodotto 256 se 4^4
    prod = verify_lexica_product(lex, max_product=400, label="micro_gate_4x4")
    # percorsi fisici teorici: per ogni simbolo 6 pagine; ordine pagine nel libro
    # 24 pagine mescolate: P(path) = prodotto scelte 1 parolapage per step
    # con 6 pagine/simbolo e 4 passi tipizzati: 6^4 = 1296 se 3 pagine... 
    # con 6 pagine/simbolo: 6^4 = 1296? Wait target says 20736 = 6^4 * something?
    # 6^4 = 1296. 12^4 = 20736. 
    # Ah: 24 pages total, physical path picks one page per symbol among pages of that symbol.
    # 6 pages per symbol → 6^4 = 1296. 
    # Prompt says 20736 = 12^4. Maybe they mean something else?
    # 6^4 * 16? No. 20736 = 12^4. Perhaps 4 symbols * 6 pages counted differently.
    # Actually: if book has 24 pages and path is any sequence of 4 page picks constrained by symbol order,
    # pages per symbol = 6, so 6^4 = 1296.
    # Target "20736 percorsi fisici teorici" might be wrong or mean occ-level: 2 occ/page * 6 pages = 12 slots/symbol → 12^4=20736.
    # Yes: physical path at occurrence level: 12 choices per symbol step → 12^4=20736.
    phys_page = 6 ** 4  # page-level
    phys_occ = (6 * d) ** 4  # occurrence-level
    auto_ok = all(len(prop["proposed"][s]) >= 1 for s in ORDER)
    cross_ok = all(
        (prop["proposed"][s][0].get("cross_check") or {}).get("compatible")
        for s in ORDER
        if prop["proposed"][s]
    )
    status = "PASS_MACHINE_EXPANSION"
    if not gate_ok_size or not pre.get("preflight_pass") or not prod.get("ok") or not auto_ok:
        status = "PARTIAL"
    if not cross_ok:
        status = "PARTIAL"
    report = {
        "status": status,
        "target": {
            "forms_per_symbol": 4,
            "d": d,
            "subsets_per_symbol": 6,
            "pages": 24,
            "occ": 48,
            "freq": 3,
            "tuples": 256,
            "physical_paths_page_level": phys_page,
            "physical_paths_occ_level": phys_occ,
            "note_paths": "20736 = (6*d)^4 a livello occorrenze; 6^4 a livello pagine",
        },
        "proposal": prop,
        "preflight": pre,
        "product": prod,
        "auto_new_per_symbol": {s: [c["form"] for c in prop["proposed"][s]] for s in ORDER},
        "missing_roles": missing,
        "CERTIFIED": False,
        "touches_current": False,
        "R00": "PARTIAL",
        "S01": True,
        "S02": False,
        "LOCK": False,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "S01_EXPANSION_REPORT.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    # tracce editoriali nuove (solo prodotto se FULL e <=256)
    if prod.get("verification_mode") == "FULL" and prod.get("product_n", 0) <= 256:
        family = {"symbols": ORDER, "lexica": lex, "lock": FS.LOCK}
        rows = []
        for i, t in enumerate(cartesian([lex[s] for s in ORDER]), 1):
            vr = verify_trace(list(t), list(ORDER), family=family)
            rows.append(
                {
                    "trace_id": f"s01_t{i:03d}",
                    "surface": vr.get("surface"),
                    "words": list(t),
                    "overall_machine": vr.get("overall_machine"),
                    "S_human": "UNKNOWN",
                    "notes": "",
                    "gate": "S01",
                }
            )
        (OUT / "TRACES_S01_EDITORIAL.jsonl").write_text(
            "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n",
            encoding="utf-8",
        )
        report["traces_s01_n"] = len(rows)
    return report


def incremental_one_slot(symbol: str, form: str) -> dict[str, Any]:
    """3->4 su un solo ruolo: +27 tuple, totale 108."""
    lex = {s: list(FS.LEXICA[s]) for s in ORDER}
    if form not in lex[symbol]:
        lex[symbol].append(form)
    base = verify_lexica_product(FS.LEXICA, label="baseline_81")
    new = verify_lexica_product(lex, label=f"plus_{symbol}_{form}")
    return {
        "symbol": symbol,
        "form": form,
        "baseline": base,
        "expanded": new,
        "new_tuples_expected": 27,
        "total_expected": 108,
        "observed_total": new.get("product_n"),
    }
