"""Espansione S01 — gate automatico = ricerca AUTONOMA (senza seed)."""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any

from symbolic import family_spec as FS
from symbolic.candidate_search import (
    cross_check_with_family,
    search_all_roles,
)
from symbolic.combinatorics import cartesian, subsets
from symbolic.preflight import preflight_book, preflight_symbol
from symbolic.verify_trace import verify_trace

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "symbolic" / "out"
ORDER = list(FS.SYMBOLS)


def stable_trace_id(family_id: str, words: list[str], symbols: list[str]) -> str:
    raw = family_id + "|" + "|".join(symbols) + "|" + "|".join(words)
    return "tr_" + hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def _pick_autonomous(candidates: list[dict]) -> tuple[dict | None, str]:
    """Solo ranking generale gia' applicato in candidate_search (no word prefs)."""
    for c in candidates:
        if c.get("via") == "seed_lookup":
            continue
        if not c.get("unusual") and c.get("matched_readings"):
            return c, "autonomous_rank_general"
    for c in candidates:
        if c.get("via") != "seed_lookup":
            return c, "autonomous_fallback"
    return None, "none"


def _pick_guided(candidates: list[dict]) -> tuple[dict | None, str]:
    """Modalita' A: preferisce suggerimenti SEED se lock+disponibili."""
    for c in candidates:
        if c.get("via") == "seed_lookup" and c.get("matched_readings"):
            return c, "guided_seed_preferred"
    if candidates:
        return candidates[0], "guided_rank_fallback"
    return None, "none"


def propose_expansion(
    max_new_per_role: int = 1,
    *,
    mode: str = "autonomous",
) -> dict[str, Any]:
    t0 = time.perf_counter()
    search = search_all_roles(mode=mode, exclude_original=True, max_keep=50)  # type: ignore[arg-type]
    proposed: dict[str, list[dict]] = {}
    notes = []
    context_incompat: list[dict] = []
    for sym in ORDER:
        cands = search["roles"][sym]["candidates"]
        chosen = []
        used: set[str] = set()
        for _ in range(max_new_per_role):
            pool = [c for c in cands if c["form"] not in used]
            if mode == "autonomous":
                pick, how = _pick_autonomous(pool)
            else:
                pick, how = _pick_guided(pool)
            if not pick:
                break
            cross = cross_check_with_family(sym, pick["form"], FS.LEXICA)
            item = {
                "form": pick["form"],
                "lemma": pick.get("lemma"),
                "via": pick.get("via"),
                "mode": mode,
                "selection": how,
                "matched_readings": pick.get("matched_readings"),
                "pertinent_tag": pick.get("pertinent_tag"),
                "cross_check": cross,
                "auto_discovered": mode == "autonomous" and pick.get("via") != "seed_lookup",
                "editorial_human": "UNKNOWN",
            }
            if not cross.get("compatible"):
                context_incompat.append(
                    {
                        "symbol": sym,
                        "form": pick["form"],
                        "kept_in_general_lexicon": True,
                        "incompatible_in_family_context": True,
                        "cross": cross,
                    }
                )
                # prova prossimo candidato
                used.add(pick["form"])
                continue
            chosen.append(item)
            used.add(pick["form"])
            notes.append(
                f"{sym}:{pick['form']} via={pick.get('via')} sel={how} "
                f"tag={pick.get('pertinent_tag')} cross={cross.get('status')}"
            )
        proposed[sym] = chosen
    expanded = {s: list(FS.LEXICA[s]) + [c["form"] for c in proposed[s]] for s in ORDER}
    return {
        "mode": mode,
        "search_metrics": {s: search["roles"][s]["metrics"] for s in ORDER},
        "proposed": proposed,
        "expanded_lexica": expanded,
        "original_lexica": dict(FS.LEXICA),
        "editorial_notes": notes,
        "context_incompatibilities": context_incompat,
        "seconds": round(time.perf_counter() - t0, 3),
        "note": (
            "Gate automatico = autonomous senza SEED/_PREF. "
            "Parole incompatibili nel contesto famiglia non cancellate dal patrimonio generale."
        ),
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
            "note": "tuple teoriche > verificate; non PASS",
        }
    product = list(cartesian([lexica[s] for s in ORDER]))
    traces = [verify_trace(list(t), list(ORDER), family=family) for t in product]
    n_pass = sum(1 for t in traces if t["overall_machine"] == "PASS_MACHINE")
    n_fail = sum(1 for t in traces if t["overall_machine"] == "FAIL")
    return {
        "label": label,
        "ok": n_fail == 0 and n_pass == len(traces),
        "product_n": len(product),
        "pass": n_pass,
        "fail": n_fail,
        "verification_mode": "FULL",
        "counterexamples": [
            {"surface": t.get("surface"), "overall": t.get("overall_machine")}
            for t in traces
            if t["overall_machine"] == "FAIL"
        ][:20],
        "sizes": {s: len(lexica[s]) for s in ORDER},
    }


def micro_gate_s01(*, d: int = 2, r_max: int = 3) -> dict[str, Any]:
    """Gate automatico: solo autonomous. 4x4 non forzato."""
    prop = propose_expansion(max_new_per_role=1, mode="autonomous")
    guided = propose_expansion(max_new_per_role=1, mode="guided")
    lex = prop["expanded_lexica"]
    n_new = sum(len(prop["proposed"][s]) for s in ORDER)
    pages_forms: dict[str, list[list[str]]] = {}
    pre_reports = {}
    for s in ORDER:
        vocab = lex[s]
        pages = [list(x) for x in subsets(vocab, d)] if len(set(vocab)) >= d else []
        pages_forms[s] = pages
        pre_reports[s] = preflight_symbol(vocab, pages, d=d, r_max=r_max)
    product_n = 1
    for s in ORDER:
        product_n *= len(lex[s])
    pre = preflight_book(pre_reports, product_n)
    prod = verify_lexica_product(lex, max_product=400, label="micro_gate_auto")
    auto_ok = all(len(prop["proposed"][s]) >= 1 for s in ORDER)
    all_auto = all(
        c.get("auto_discovered") for s in ORDER for c in prop["proposed"][s]
    )
    status = "PASS_MACHINE_EXPANSION"
    if not auto_ok or not all_auto:
        status = "PARTIAL"
    if not pre.get("preflight_pass") or not prod.get("ok"):
        status = "PARTIAL"
    # pagine sperimentali (non CURRENT)
    exp_pages = []
    for s in ORDER:
        for i, forms in enumerate(pages_forms[s]):
            exp_pages.append(
                {
                    "page_id": f"s01_{s}_{i}",
                    "symbol": s,
                    "form_set": forms,
                    "experimental": True,
                }
            )
    # tracce stabili
    family = {"symbols": ORDER, "lexica": lex, "lock": FS.LOCK}
    rows = []
    if prod.get("verification_mode") == "FULL":
        for t in cartesian([lex[s] for s in ORDER]):
            vr = verify_trace(list(t), list(ORDER), family=family)
            tid = stable_trace_id(FS.FAMILY_ID + "_S01EXP", list(t), list(ORDER))
            rows.append(
                {
                    "trace_id": tid,
                    "surface": vr.get("surface"),
                    "words": list(t),
                    "overall_machine": vr.get("overall_machine"),
                    "PASS_FORMAL": vr.get("PASS_FORMAL"),
                    "PASS_SCHEMA": vr.get("PASS_SCHEMA"),
                    "S_human": "UNKNOWN",
                    "notes": "",
                    "gate": "S01",
                    "family_id": FS.FAMILY_ID + "_S01EXP",
                }
            )
        # merge preservando annotazioni per trace_id
        prev_path = OUT / "TRACES_S01_EDITORIAL.jsonl"
        prev = {}
        if prev_path.is_file():
            for line in prev_path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    old = json.loads(line)
                    prev[old.get("trace_id")] = old
        for r in rows:
            old = prev.get(r["trace_id"]) or {}
            for k in ("S_human", "S_ai_assisted", "notes", "provenance"):
                if old.get(k) is not None:
                    r[k] = old[k]
        OUT.mkdir(parents=True, exist_ok=True)
        prev_path.write_text(
            "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n",
            encoding="utf-8",
        )
    report = {
        "status": status,
        "mode_gate": "autonomous",
        "n_new_words": n_new,
        "auto_new_per_symbol": {s: [c["form"] for c in prop["proposed"][s]] for s in ORDER},
        "matched_readings": {
            s: (prop["proposed"][s][0].get("matched_readings") if prop["proposed"][s] else None)
            for s in ORDER
        },
        "guided_comparison": {
            s: [c["form"] for c in guided["proposed"][s]] for s in ORDER
        },
        "proposal": prop,
        "preflight": pre,
        "product": prod,
        "experimental_pages": exp_pages,
        "traces_n": len(rows),
        "CERTIFIED": False,
        "touches_current": False,
        "R00": "PARTIAL",
        "S01": True,
        "S02": False,
        "LOCK": False,
        "weak_editorial_examples": [
            "non giudicate automaticamente; scale S0-S3 umane",
        ],
    }
    (OUT / "S01_EXPANSION_REPORT.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (OUT / "S01_EXPERIMENTAL_PAGES.json").write_text(
        json.dumps({"pages": exp_pages, "lexica": lex}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return report


def incremental_one_slot(symbol: str, form: str) -> dict[str, Any]:
    lex = {s: list(FS.LEXICA[s]) for s in ORDER}
    if form not in lex[symbol]:
        lex[symbol].append(form)
    return {
        "symbol": symbol,
        "form": form,
        "baseline": verify_lexica_product(FS.LEXICA, label="baseline_81"),
        "expanded": verify_lexica_product(lex, label=f"plus_{symbol}_{form}"),
        "cross": cross_check_with_family(symbol, form, FS.LEXICA),
    }
