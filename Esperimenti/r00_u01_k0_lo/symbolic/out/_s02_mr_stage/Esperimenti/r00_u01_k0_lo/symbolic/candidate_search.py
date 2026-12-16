"""Ricerca candidati Morph-it: guidata (A) vs autonoma (B); ranking confrontabile."""
from __future__ import annotations

import re
import time
from itertools import product as iproduct
from typing import Any, Literal

from symbolic import family_spec as FS
from symbolic.freq_rank import (
    compare_strategies,
    enrich_candidate,
    sort_candidates,
    stratified_prefixes,
)
from symbolic.morph_lock import connect, lock_word, resolve_db
from symbolic.morph_tags import ROLE_SPECS, sql_patterns_for_role
from symbolic.verify_trace import verify_trace

Mode = Literal["guided", "autonomous"]
Strategy = Literal["alpha_poly", "familiarity_proxy", "paradigm_breadth", "editorial_filter"]

_RE_OK = re.compile(r"^[A-Za-zÀ-ÖØ-öø-ÿ']+$")
_BLACK_SUB = ("ndranghet", "mafia", "camorr", "drog", "porno", "http", "www")
ORDER = list(FS.SYMBOLS)
MAX_CROSS = 400

SEED_FORMS: dict[str, tuple[str, ...]] = {
    "square": ("ascolti", "trovi", "custodisci", "ricordi", "segui", "apri"),
    "triangle": ("lentamente", "pienamente", "sinceramente", "fortemente"),
    "rhombus": ("profonde", "antiche", "silenziose", "segrete", "aperte", "vive"),
    "circle": ("ferite", "tracce", "memorie", "parole", "soglie", "radici"),
}


def _unusual(form: str, lemma: str) -> bool:
    if any(ch.isdigit() for ch in form) or "-" in form or form.startswith("'"):
        return True
    if len(form) > 16 or len(form) < 4:
        return True
    low = (form + " " + lemma).lower()
    return any(b in low for b in _BLACK_SUB)


def _acceptable_surface(form: str) -> bool:
    if not form or not _RE_OK.match(form):
        return False
    if any(ch.isdigit() for ch in form) or (form[0].isupper() and "." in form):
        return False
    return 4 <= len(form) <= 16


def _matched_summary(lock_res: dict) -> list[dict]:
    out = []
    for m in lock_res.get("matched") or []:
        out.append(
            {
                "form": m.get("form"),
                "lemma": m.get("lemma"),
                "tag": m.get("tag"),
                "parsed": m.get("parsed"),
            }
        )
    return out


def _sql_from_spec(spec: dict | None) -> list[str]:
    if not spec:
        return []
    pos = spec.get("pos")
    if pos == "VER":
        mood = spec.get("mood") or "ind"
        tense = spec.get("tense") or "pres"
        person = spec.get("person") or "2"
        number = spec.get("number") or "s"
        if tense == "fut":
            return [f"VER:{mood}+fut+{person}+{number}"]
        if mood == "inf" or tense == "inf":
            return ["VER:inf"]
        return [f"VER:{mood}+{tense}+{person}+{number}"]
    if pos == "ADV":
        return ["ADV"]
    if pos == "ADJ":
        return ["ADJ:pos+f+p"]
    if pos == "NOUN-F":
        return ["NOUN-F:p"]
    if pos == "NOUN-M":
        return ["NOUN-M:p"]
    return []


def _scan_stratified(con, patterns: list[str], per_bucket: int) -> list[tuple]:
    """Campiona per prefisso A-Z: non equivale a ricerca globale esaustiva."""
    rows_out: list[tuple] = []
    seen: set[str] = set()
    prefixes = stratified_prefixes(26)  # tutte le iniziali a-z
    for pat in patterns:
        for pref in prefixes:
            if pat == "ADV":
                sql = (
                    "SELECT form, lemma, tag FROM morph WHERE tag = ? "
                    "AND lower(substr(form,1,1)) = ? "
                    "ORDER BY form COLLATE NOCASE LIMIT ?"
                )
                rows = con.execute(sql, (pat, pref, per_bucket)).fetchall()
            else:
                sql = (
                    "SELECT form, lemma, tag FROM morph WHERE (tag = ? OR tag LIKE ?) "
                    "AND lower(substr(form,1,1)) = ? "
                    "ORDER BY form COLLATE NOCASE LIMIT ?"
                )
                rows = con.execute(sql, (pat, pat + "+%", pref, per_bucket)).fetchall()
            for form, lemma, tag in rows:
                if form in seen:
                    continue
                seen.add(form)
                rows_out.append((form, lemma, tag, "tag_scan_stratified"))
    return rows_out


def query_role_candidates(
    symbol: str,
    *,
    mode: Mode = "autonomous",
    per_bucket: int = 25,
    max_keep: int = 40,
    exclude: set[str] | None = None,
    strategy: Strategy = "paradigm_breadth",
    con=None,
    cancel_flag: list | None = None,
    role_spec: dict | None = None,
    lock: dict | None = None,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    own = con is None
    if own:
        con = connect()
    exclude = set(exclude or [])
    rspec = role_spec or ROLE_SPECS.get(symbol)
    lspec = lock or FS.LOCK.get(symbol) or {}
    patterns = sql_patterns_for_role(symbol) if not role_spec else _sql_from_spec(rspec)
    initial: list[dict[str, Any]] = []
    seen: set[str] = set()
    try:
        db_path = str(resolve_db())
        if mode == "guided":
            for form in SEED_FORMS.get(symbol) or ():
                if cancel_flag and cancel_flag[0]:
                    break
                rows = con.execute(
                    "SELECT form, lemma, tag FROM morph WHERE form = ?", (form,)
                ).fetchall()
                for f, lemma, tag in rows:
                    if f in seen:
                        continue
                    seen.add(f)
                    initial.append(
                        {"form": f, "lemma": lemma, "tag": tag, "via": "seed_lookup"}
                    )
        for form, lemma, tag, via in _scan_stratified(con, patterns, per_bucket):
            if cancel_flag and cancel_flag[0]:
                break
            if form in seen:
                continue
            seen.add(form)
            initial.append({"form": form, "lemma": lemma, "tag": tag, "via": via})
        filtered = []
        for row in initial:
            if row["form"] in exclude or not _acceptable_surface(row["form"]):
                continue
            filtered.append(
                {**row, "unusual": _unusual(row["form"], row["lemma"] or "")}
            )
        verified = []
        incompatible = []
        unknown = []
        for row in filtered:
            if cancel_flag and cancel_flag[0]:
                break
            r = lock_word(row["form"], lspec, con, symbol=symbol)
            matched = _matched_summary(r)
            matched = [m for m in matched if m.get("form") == row["form"]]
            # lemma matched deve essere nelle readings
            readings = r.get("readings") or []
            lemmas = {x.get("lemma") for x in readings if isinstance(x, dict)}
            matched = [m for m in matched if m.get("lemma") in lemmas]
            entry = enrich_candidate(
                {
                    **row,
                    "lock_status": r["status"] if matched or r["status"] != "PASS" else "FAIL",
                    "matched_n": len(matched),
                    "matched_readings": matched,
                    "readings_n": r.get("readings_n"),
                    "pertinent_tag": (matched[0]["tag"] if matched else None),
                    "source": "morphit_048",
                    "db": db_path,
                    "role_spec": rspec,
                    "mode": mode,
                },
                con,
            )
            if r["status"] == "PASS" and matched:
                entry["lock_status"] = "PASS"
                verified.append(entry)
            elif r["status"] == "UNKNOWN":
                unknown.append(entry)
            else:
                incompatible.append(entry)
        kept = sort_candidates(verified, strategy=strategy)[:max_keep]
        cmp = compare_strategies(verified, top_n=min(20, len(verified)))
        was_cancelled = bool(cancel_flag and cancel_flag[0])
        return {
            "symbol": symbol,
            "mode": mode,
            "strategy": strategy,
            "role": rspec,
            "cancelled": was_cancelled,
            "status": "CANCELLED" if was_cancelled else "OK",
            "coverage_note": (
                "scan per tutte le iniziali a-z con LIMIT per bucket; "
                "NON ricerca globale esaustiva del DB"
            ),
            "metrics": {
                "initial": len(initial),
                "filtered": len(filtered),
                "verified": len(verified),
                "incompatible": len(incompatible),
                "unknown": len(unknown),
                "kept": len(kept),
                "seconds": round(time.perf_counter() - t0, 3),
                "db": db_path,
                "scan": "stratified_prefix",
                "per_bucket": per_bucket,
                "ranking": strategy,
                "cancelled": was_cancelled,
            },
            "candidates": kept if not was_cancelled else [],
            "ranking_comparison": cmp if not was_cancelled else {},
            "incompatible_sample": incompatible[:8],
            "unknown_sample": unknown[:5],
            "filters_doc": [
                "mode guided|autonomous",
                "autonomous: no SEED_FORMS",
                "surface 4-16 alpha",
                "matched_readings: form==query e ROLE_SPECS",
                "ranking paradigm_breadth (NON frequenza corpus) vs alpha_poly",
            ],
        }
    finally:
        if own:
            con.close()


def cross_check_with_family(
    symbol: str,
    form: str,
    base_lexica: dict[str, list[str]] | None = None,
    *,
    max_traces: int = MAX_CROSS,
) -> dict[str, Any]:
    lex = {k: list(v) for k, v in (base_lexica or FS.LEXICA).items()}
    if form not in lex[symbol]:
        lex[symbol] = list(lex[symbol]) + [form]
    pools = []
    for s in ORDER:
        if s == symbol:
            pools.append([form])
        else:
            pools.append(list(lex[s]))
    theoretical = 1
    for p in pools:
        theoretical *= max(len(p), 0)
    if theoretical == 0:
        return {
            "symbol": symbol,
            "form": form,
            "combos_total_theoretical": 0,
            "combos_checked": 0,
            "compatible": False,
            "status": "INVALID",
            "reason": "empty_product",
        }
    if theoretical > max_traces:
        return {
            "symbol": symbol,
            "form": form,
            "combos_total_theoretical": theoretical,
            "combos_checked": 0,
            "compatible": False,
            "status": "BLOCKED",
            "reason": f"theoretical={theoretical}>{max_traces}",
        }
    family = {"symbols": ORDER, "lexica": lex, "lock": FS.LOCK}
    traces = [
        verify_trace(list(t), list(ORDER), family=family) for t in iproduct(*pools)
    ]
    n_pass = sum(1 for t in traces if t.get("overall_machine") == "PASS_MACHINE")
    n_fail = sum(1 for t in traces if t.get("overall_machine") == "FAIL")
    n_val_unk = sum(
        1 for t in traces if (t.get("valence") or {}).get("status") == "UNKNOWN"
    )
    n_val_pass = sum(
        1 for t in traces if (t.get("valence") or {}).get("status") == "PASS"
    )
    compatible_machine = n_fail == 0 and n_pass == len(traces) and len(traces) > 0
    compatible_valence = compatible_machine and n_val_unk == 0 and n_val_pass == len(traces)
    return {
        "symbol": symbol,
        "form": form,
        "combos_checked": len(traces),
        "combos_total_theoretical": theoretical,
        "pass": n_pass,
        "fail": n_fail,
        "unknown_valence_traces": n_val_unk,
        "valence_pass_traces": n_val_pass,
        "other": len(traces) - n_pass - n_fail,
        "compatible_machine": compatible_machine,
        "compatible_valence_documented": compatible_valence,
        # selezione espansione: richiede anche valenza documentata
        "compatible": compatible_valence,
        "status": "FULL",
        "sample_fail": [
            t.get("surface") for t in traces if t.get("overall_machine") == "FAIL"
        ][:5],
    }


def search_all_roles(
    *,
    mode: Mode = "autonomous",
    exclude_original: bool = True,
    max_keep: int = 25,
    strategy: Strategy = "paradigm_breadth",
    cancel_flag: list | None = None,
) -> dict[str, Any]:
    exclude_map = {s: set(FS.LEXICA[s]) if exclude_original else set() for s in ORDER}
    con = connect()
    try:
        by = {
            sym: query_role_candidates(
                sym,
                mode=mode,
                max_keep=max_keep,
                exclude=exclude_map[sym],
                strategy=strategy,
                con=con,
                cancel_flag=cancel_flag,
            )
            for sym in ORDER
        }
        cancelled = bool(
            (cancel_flag and cancel_flag[0])
            or any((by[s] or {}).get("cancelled") for s in ORDER)
        )
        return {
            "mode": mode,
            "strategy": strategy,
            "roles": by,
            "family_id": FS.FAMILY_ID,
            "original_lexica": FS.LEXICA,
            "cancelled": cancelled,
            "status": "CANCELLED" if cancelled else "OK",
        }
    finally:
        con.close()
