"""Espansione S01 — retry candidati entro budget; gate = autonomous."""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any

from symbolic import family_spec as FS
from symbolic.candidate_search import cross_check_with_family, search_all_roles
from symbolic.combinatorics import cartesian, subsets
from symbolic.freq_rank import compare_strategies
from symbolic.preflight import preflight_book, preflight_symbol
from symbolic.valence_rules import check_od_frame
from symbolic.verify_trace import verify_trace

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "symbolic" / "out"
ORDER = list(FS.SYMBOLS)
ATTEMPT_BUDGET = 40  # tentativi per ruolo (indipendente da max_new)


def stable_trace_id(family_id: str, words: list[str], symbols: list[str]) -> str:
    raw = family_id + "|" + "|".join(symbols) + "|" + "|".join(words)
    return "tr_" + hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def _pick_autonomous(
    candidates: list[dict],
    *,
    require_valence_pass: bool = False,
) -> tuple[dict | None, str]:
    for c in candidates:
        if c.get("via") == "seed_lookup":
            continue
        if require_valence_pass and not _valence_ok_for_square(c.get("form") or ""):
            continue
        if not c.get("unusual") and c.get("matched_readings"):
            return c, "autonomous_familiarity_rank"
    for c in candidates:
        if c.get("via") == "seed_lookup":
            continue
        if require_valence_pass and not _valence_ok_for_square(c.get("form") or ""):
            continue
        return c, "autonomous_fallback"
    return None, "none"


def _pick_guided(candidates: list[dict]) -> tuple[dict | None, str]:
    for c in candidates:
        if c.get("via") == "seed_lookup" and c.get("matched_readings"):
            return c, "guided_seed_preferred"
    if candidates:
        return candidates[0], "guided_rank_fallback"
    return None, "none"


def _valence_ok_for_square(form: str) -> bool:
    st = check_od_frame(form).get("status")
    return st == "PASS"  # UNKNOWN/FAIL non selezionati per espansione square


def propose_expansion(
    max_new_per_role: int = 1,
    *,
    mode: str = "autonomous",
    attempt_budget: int = ATTEMPT_BUDGET,
    cancel_flag: list | None = None,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    search = search_all_roles(
        mode=mode,  # type: ignore[arg-type]
        exclude_original=True,
        max_keep=80,
        strategy="familiarity_proxy",
        cancel_flag=cancel_flag,
    )
    proposed: dict[str, list[dict]] = {}
    notes = []
    context_incompat: list[dict] = []
    attempts_log: list[dict] = []
    for sym in ORDER:
        if cancel_flag and cancel_flag[0]:
            break
        cands = list(search["roles"][sym]["candidates"])
        chosen = []
        used: set[str] = set()
        attempts = 0
        while len(chosen) < max_new_per_role and attempts < attempt_budget:
            if cancel_flag and cancel_flag[0]:
                break
            pool = [c for c in cands if c["form"] not in used]
            need_val = sym == "square" and mode == "autonomous"
            pick, how = (
                _pick_autonomous(pool, require_valence_pass=need_val)
                if mode == "autonomous"
                else _pick_guided(pool)
            )
            if not pick:
                attempts_log.append({"symbol": sym, "stop": "no_more_candidates"})
                break
            attempts += 1
            used.add(pick["form"])
            # lessico temporaneo con gia' scelti in questo round
            tmp = {s: list(FS.LEXICA[s]) for s in ORDER}
            for s2, items in proposed.items():
                for it in items:
                    if it["form"] not in tmp[s2]:
                        tmp[s2].append(it["form"])
            for it in chosen:
                if it["form"] not in tmp[sym]:
                    tmp[sym].append(it["form"])
            cross = cross_check_with_family(sym, pick["form"], tmp)
            item = {
                "form": pick["form"],
                "lemma": pick.get("lemma"),
                "via": pick.get("via"),
                "mode": mode,
                "selection": how,
                "matched_readings": pick.get("matched_readings"),
                "pertinent_tag": pick.get("pertinent_tag"),
                "familiarity_score": pick.get("familiarity_score"),
                "cross_check": cross,
                "auto_discovered": mode == "autonomous" and pick.get("via") != "seed_lookup",
                "editorial_human": "UNKNOWN",
                "attempt_n": attempts,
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
                attempts_log.append(
                    {"symbol": sym, "form": pick["form"], "reject": "cross_fail", "attempt": attempts}
                )
                continue
            chosen.append(item)
            notes.append(
                f"{sym}:{pick['form']} via={pick.get('via')} sel={how} "
                f"fam={pick.get('familiarity_score')} cross={cross.get('status')}"
            )
            attempts_log.append(
                {"symbol": sym, "form": pick["form"], "accept": True, "attempt": attempts}
            )
        proposed[sym] = chosen
    expanded = {s: list(FS.LEXICA[s]) + [c["form"] for c in proposed[s]] for s in ORDER}
    # compatibilita' multi-new insieme
    multi = None
    if all(proposed[s] for s in ORDER):
        multi = verify_lexica_product(expanded, max_product=400, label="multi_new_together")
    rank_cmp = {
        s: (search["roles"][s].get("ranking_comparison") or {}) for s in ORDER
    }
    return {
        "mode": mode,
        "attempt_budget": attempt_budget,
        "attempts_log": attempts_log,
        "search_metrics": {s: search["roles"][s]["metrics"] for s in ORDER},
        "ranking_comparison": rank_cmp,
        "proposed": proposed,
        "expanded_lexica": expanded,
        "original_lexica": dict(FS.LEXICA),
        "multi_new_product": multi,
        "editorial_notes": notes,
        "context_incompatibilities": context_incompat,
        "seconds": round(time.perf_counter() - t0, 3),
        "note": (
            "Gate = autonomous; retry entro attempt_budget; "
            "square richiede valence PASS (evidenza positiva)."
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
        }
    product = list(cartesian([lexica[s] for s in ORDER]))
    traces = [verify_trace(list(t), list(ORDER), family=family) for t in product]
    n_pass = sum(1 for t in traces if t["overall_machine"] == "PASS_MACHINE")
    n_fail = sum(1 for t in traces if t["overall_machine"] == "FAIL")
    n_formal = sum(1 for t in traces if t.get("PASS_FORMAL"))
    n_schema = sum(1 for t in traces if t.get("PASS_SCHEMA"))
    n_val_pass = sum(1 for t in traces if (t.get("valence") or {}).get("status") == "PASS")
    n_val_unk = sum(
        1 for t in traces if (t.get("valence") or {}).get("status") == "UNKNOWN"
    )
    ok_machine = n_fail == 0 and n_pass == len(traces) and len(traces) > 0
    ok_valence = ok_machine and n_val_unk == 0 and n_val_pass == len(traces)
    return {
        "label": label,
        "ok_machine": ok_machine,
        "ok_valence_documented": ok_valence,
        "ok": ok_valence,  # non vendere ok senza valenza documentata
        "product_n": len(product),
        "pass": n_pass,
        "fail": n_fail,
        "pass_formal_n": n_formal,
        "pass_schema_n": n_schema,
        "valence_pass_n": n_val_pass,
        "valence_unknown_n": n_val_unk,
        "verification_mode": "FULL",
        "editorial_quality": "UNKNOWN_NOT_CERTIFIED",
        "counterexamples": [
            {"surface": t.get("surface"), "overall": t.get("overall_machine")}
            for t in traces
            if t["overall_machine"] == "FAIL"
        ][:20],
        "sizes": {s: len(lexica[s]) for s in ORDER},
    }


def micro_gate_s01(
    *,
    d: int = 2,
    r_max: int = 3,
    cancel_flag: list | None = None,
) -> dict[str, Any]:
    prop = propose_expansion(
        max_new_per_role=1, mode="autonomous", cancel_flag=cancel_flag
    )
    guided = propose_expansion(
        max_new_per_role=1, mode="guided", cancel_flag=cancel_flag
    )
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
    if not pre.get("preflight_pass") or not prod.get("ok_machine"):
        status = "PARTIAL"
    # valenza UNKNOWN su tuple -> non dichiarare espansione pienamente documentata
    if (prod.get("valence_unknown_n") or 0) > 0 or not prod.get("ok_valence_documented"):
        status = "PARTIAL"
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
                    "valence": (vr.get("valence") or {}).get("status"),
                    "S_human": "UNKNOWN",
                    "notes": "",
                    "gate": "S01",
                    "family_id": FS.FAMILY_ID + "_S01EXP",
                }
            )
        prev_path = OUT / "TRACES_S01_EDITORIAL.jsonl"
        prev = {}
        if prev_path.is_file():
            for line in prev_path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    old = json.loads(line)
                    prev[old.get("trace_id")] = old
        for r in rows:
            old = prev.get(r["trace_id"]) or {}
            for k in ("S_human", "S_ai_assisted", "notes", "editorial_tags", "provenance"):
                if old.get(k) is not None:
                    r[k] = old[k]
        OUT.mkdir(parents=True, exist_ok=True)
        prev_path.write_text(
            "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n",
            encoding="utf-8",
        )
    # campione editoriale assistito (non certificazione)
    editorial_sample = [
        {"surface": r["surface"], "note": "UNKNOWN_human"} for r in rows[:8]
    ]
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
        "levels_summary": {
            "formal_ok": prod.get("pass_formal_n"),
            "schema_ok": prod.get("pass_schema_n"),
            "valence_pass": prod.get("valence_pass_n"),
            "valence_unknown": prod.get("valence_unknown_n"),
            "editorial": "UNKNOWN_NOT_CERTIFIED",
        },
        "editorial_assist_sample": editorial_sample,
        "experimental_pages": exp_pages,
        "traces_n": len(rows),
        "CERTIFIED": False,
        "touches_current": False,
        "R00": "PARTIAL",
        "S01": True,
        "S02": False,
        "LOCK": False,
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
