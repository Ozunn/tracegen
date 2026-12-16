"""Micro-gate S01 con cancellazione sicura (no commit parziale)."""
from __future__ import annotations

import json
from typing import Any

from symbolic import family_spec as FS
from symbolic.combinatorics import cartesian, subsets
from symbolic.expansion_s01 import (
    ORDER,
    OUT,
    propose_expansion,
    stable_trace_id,
    verify_lexica_product,
)
from symbolic.preflight import preflight_book, preflight_symbol
from symbolic.verify_trace import verify_trace


def _cancel_payload(reason: str, **extra: Any) -> dict[str, Any]:
    return {
        "status": "CANCELLED",
        "cancelled": True,
        "committed": False,
        "reason": reason,
        "touches_current": False,
        "R00": "PARTIAL",
        "S01": True,
        "S02": False,
        "LOCK": False,
        "CERTIFIED": False,
        **extra,
    }


def micro_gate_s01(
    *,
    d: int = 2,
    r_max: int = 3,
    cancel_flag: list | None = None,
) -> dict[str, Any]:
    if cancel_flag and cancel_flag[0]:
        return _cancel_payload("cancel_before_gate")
    prev_report = OUT / "S01_EXPANSION_REPORT.json"
    prev_pages = OUT / "S01_EXPERIMENTAL_PAGES.json"
    prev_traces = OUT / "TRACES_S01_EDITORIAL.jsonl"
    snap = {
        "report": prev_report.read_text(encoding="utf-8") if prev_report.is_file() else None,
        "pages": prev_pages.read_text(encoding="utf-8") if prev_pages.is_file() else None,
        "traces": prev_traces.read_text(encoding="utf-8") if prev_traces.is_file() else None,
    }

    def _restore() -> None:
        if snap["report"] is not None:
            prev_report.write_text(snap["report"], encoding="utf-8")
        if snap["pages"] is not None:
            prev_pages.write_text(snap["pages"], encoding="utf-8")
        if snap["traces"] is not None:
            prev_traces.write_text(snap["traces"], encoding="utf-8")

    prop = propose_expansion(max_new_per_role=1, mode="autonomous", cancel_flag=cancel_flag)
    if prop.get("cancelled") or (cancel_flag and cancel_flag[0]):
        return _cancel_payload(prop.get("reason") or "cancel_during_autonomous", proposal=prop)
    guided = propose_expansion(max_new_per_role=1, mode="guided", cancel_flag=cancel_flag)
    if guided.get("cancelled") or (cancel_flag and cancel_flag[0]):
        return _cancel_payload(guided.get("reason") or "cancel_during_guided")
    lex = prop["expanded_lexica"]
    proposed = prop.get("proposed") or {s: [] for s in ORDER}
    n_new = sum(len(proposed.get(s) or []) for s in ORDER)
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
    if cancel_flag and cancel_flag[0]:
        return _cancel_payload("cancel_before_product")
    pre = preflight_book(pre_reports, product_n)
    prod = verify_lexica_product(lex, max_product=400, label="micro_gate_auto")
    auto_ok = all(len(proposed.get(s) or []) >= 1 for s in ORDER)
    all_auto = all(c.get("auto_discovered") for s in ORDER for c in (proposed.get(s) or []))
    status = "PASS_MACHINE_EXPANSION"
    if not auto_ok or not all_auto:
        status = "PARTIAL"
    if not pre.get("preflight_pass") or not prod.get("ok_machine"):
        status = "PARTIAL"
    if (prod.get("valence_unknown_n") or 0) > 0 or not prod.get("ok_valence_documented"):
        status = "PARTIAL"
    exp_pages = [
        {"page_id": f"s01_{s}_{i}", "symbol": s, "form_set": forms, "experimental": True}
        for s in ORDER
        for i, forms in enumerate(pages_forms[s])
    ]
    family = {"symbols": ORDER, "lexica": lex, "lock": FS.LOCK}
    rows: list[dict] = []
    if prod.get("verification_mode") == "FULL":
        if cancel_flag and cancel_flag[0]:
            return _cancel_payload("cancel_before_trace_commit")
        for t in cartesian([lex[s] for s in ORDER]):
            if cancel_flag and cancel_flag[0]:
                _restore()
                return _cancel_payload("cancel_during_trace_build")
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
        prev = {}
        if prev_traces.is_file():
            for line in prev_traces.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    old = json.loads(line)
                    prev[old.get("trace_id")] = old
        for r in rows:
            old = prev.get(r["trace_id"]) or {}
            for k in ("S_human", "S_ai_assisted", "notes", "editorial_tags", "provenance"):
                if old.get(k) is not None:
                    r[k] = old[k]
        OUT.mkdir(parents=True, exist_ok=True)
        prev_traces.write_text(
            "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n",
            encoding="utf-8",
        )
    gprop = guided.get("proposed") or {s: [] for s in ORDER}
    report = {
        "status": status,
        "cancelled": False,
        "committed": True,
        "mode_gate": "autonomous",
        "n_new_words": n_new,
        "auto_new_per_symbol": {
            s: [c["form"] for c in (proposed.get(s) or [])] for s in ORDER
        },
        "matched_readings": {
            s: (
                (proposed.get(s) or [{}])[0].get("matched_readings")
                if proposed.get(s)
                else None
            )
            for s in ORDER
        },
        "guided_comparison": {s: [c["form"] for c in (gprop.get(s) or [])] for s in ORDER},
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
        "editorial_assist_sample": [
            {"surface": r["surface"], "note": "UNKNOWN_human"} for r in rows[:8]
        ],
        "experimental_pages": exp_pages,
        "traces_n": len(rows),
        "CERTIFIED": False,
        "touches_current": False,
        "R00": "PARTIAL",
        "S01": True,
        "S02": False,
        "LOCK": False,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    prev_report.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    prev_pages.write_text(
        json.dumps({"pages": exp_pages, "lexica": lex}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return report
