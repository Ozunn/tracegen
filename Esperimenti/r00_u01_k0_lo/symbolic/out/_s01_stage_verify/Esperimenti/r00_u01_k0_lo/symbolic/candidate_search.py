"""Ricerca automatica candidati Morph-it per ruolo S00 (DB reale)."""
from __future__ import annotations

import re
import time
from typing import Any

from symbolic import family_spec as FS
from symbolic.morph_lock import connect, lock_word, resolve_db
from symbolic.morph_tags import ROLE_SPECS, sql_patterns_for_role
from symbolic.verify_trace import verify_trace

# Filtri documentati (non POS-only)
_RE_OK = re.compile(r"^[A-Za-zÀ-ÖØ-öø-ÿ']+$")
_BLACK_SUB = (
    "ndranghet", "mafia", "camorr", "drog", "porno", "http", "www",
)
ORDER = list(FS.SYMBOLS)

# Semina lookup diretto (non sostituisce la query; evita bias alfabetico LIMIT)
SEED_FORMS: dict[str, tuple[str, ...]] = {
    "square": ("ascolti", "trovi", "custodisci", "ricordi", "segui", "apri"),
    "triangle": ("lentamente", "pienamente", "sinceramente", "dolcemente", "fortemente"),
    "rhombus": ("profonde", "antiche", "silenziose", "segrete", "aperte", "vive"),
    "circle": ("ferite", "tracce", "memorie", "parole", "soglie", "radici"),
}


def _unusual(form: str, lemma: str) -> bool:
    if any(ch.isdigit() for ch in form):
        return True
    if "-" in form or form.endswith(".") or form.startswith("'"):
        return True
    if len(form) > 18 or len(form) < 4:
        return True
    low = (form + " " + lemma).lower()
    return any(b in low for b in _BLACK_SUB)


def _acceptable_surface(form: str) -> bool:
    if not form or not _RE_OK.match(form):
        return False
    if any(ch.isdigit() for ch in form):
        return False
    if form[0].isupper() and "." in form:
        return False
    return len(form) >= 4 and len(form) <= 16


def query_role_candidates(
    symbol: str,
    *,
    limit_scan: int = 800,
    max_keep: int = 40,
    exclude: set[str] | None = None,
    con=None,
) -> dict[str, Any]:
    """Estrae candidati morfologici reali dal DB Morph-it completo."""
    t0 = time.perf_counter()
    own = con is None
    if own:
        con = connect()
    exclude = set(exclude or [])
    patterns = sql_patterns_for_role(symbol)
    initial: list[dict[str, Any]] = []
    seen: set[str] = set()
    try:
        db_path = str(resolve_db())
        # 1) seed esatti (fuori dall'ordine alfabetico del LIMIT)
        for form in SEED_FORMS.get(symbol) or ():
            rows = con.execute(
                "SELECT form, lemma, tag FROM morph WHERE form = ?", (form,)
            ).fetchall()
            for f, lemma, tag in rows:
                if f in seen:
                    continue
                seen.add(f)
                initial.append({"form": f, "lemma": lemma, "tag": tag, "via": "seed_lookup"})
        # 2) scansione POS/tag
        for pat in patterns:
            if pat == "ADV":
                sql = "SELECT form, lemma, tag FROM morph WHERE tag = ? LIMIT ?"
                rows = con.execute(sql, (pat, limit_scan)).fetchall()
            else:
                sql = (
                    "SELECT form, lemma, tag FROM morph WHERE tag = ? "
                    "OR tag LIKE ? LIMIT ?"
                )
                rows = con.execute(sql, (pat, pat + "+%", limit_scan)).fetchall()
            for form, lemma, tag in rows:
                if form in seen:
                    continue
                seen.add(form)
                initial.append({"form": form, "lemma": lemma, "tag": tag, "via": "tag_scan"})
        filtered = []
        for row in initial:
            form = row["form"]
            if form in exclude:
                continue
            if not _acceptable_surface(form):
                continue
            unusual = _unusual(form, row["lemma"] or "")
            filtered.append({**row, "unusual": unusual})
        # verifica strutturale lucchetto
        verified = []
        incompatible = []
        unknown = []
        for row in filtered:
            lock = FS.LOCK[symbol]
            r = lock_word(row["form"], lock, con, symbol=symbol)
            entry = {
                **row,
                "lock_status": r["status"],
                "matched_n": len(r.get("matched") or []),
                "readings_n": r.get("readings_n"),
                "source": "morphit_048",
                "db": db_path,
                "role_spec": ROLE_SPECS.get(symbol),
            }
            if r["status"] == "PASS":
                verified.append(entry)
            elif r["status"] == "UNKNOWN":
                unknown.append(entry)
            else:
                incompatible.append(entry)
            if len(verified) >= max_keep:
                break
        return {
            "symbol": symbol,
            "role": ROLE_SPECS.get(symbol),
            "metrics": {
                "initial": len(initial),
                "filtered": len(filtered),
                "verified": len(verified),
                "incompatible": len(incompatible),
                "unknown": len(unknown),
                "kept": len(verified),
                "seconds": round(time.perf_counter() - t0, 3),
                "db": db_path,
            },
            "candidates": verified,
            "incompatible_sample": incompatible[:10],
            "unknown_sample": unknown[:5],
            "filters_doc": [
                "surface alpha/accenti 4-16",
                "no digits",
                "no abbreviazioni tipiche",
                "lucchetto strutturato ROLE_SPECS",
                "POS query sola non basta",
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
    max_traces: int = 27,
) -> dict[str, Any]:
    """
    Compatibilita' con gli altri tre lessici: prodotto ristretto
    (nuova forma × 3×3×3 degli altri) verificato traccia per traccia.
    """
    lex = {k: list(v) for k, v in (base_lexica or FS.LEXICA).items()}
    if form not in lex[symbol]:
        lex[symbol] = list(lex[symbol]) + [form]
    # solo tuple che usano la nuova forma
    others = [s for s in ORDER if s != symbol]
    from itertools import product as iproduct

    pools = []
    for s in ORDER:
        if s == symbol:
            pools.append([form])
        else:
            pools.append(lex[s][:3])
    combos = list(iproduct(*pools))
    family = {"symbols": ORDER, "lexica": lex, "lock": FS.LOCK}
    traces = []
    for t in combos[:max_traces]:
        traces.append(verify_trace(list(t), list(ORDER), family=family))
    n_pass = sum(1 for t in traces if t.get("overall_machine") == "PASS_MACHINE")
    n_fail = sum(1 for t in traces if t.get("overall_machine") == "FAIL")
    n_unk = len(traces) - n_pass - n_fail
    return {
        "symbol": symbol,
        "form": form,
        "combos_checked": len(traces),
        "combos_total_theoretical": len(combos),
        "pass": n_pass,
        "fail": n_fail,
        "other": n_unk,
        "compatible": n_fail == 0 and n_pass == len(traces) and len(traces) > 0,
        "sample_fail": [
            t.get("surface")
            for t in traces
            if t.get("overall_machine") == "FAIL"
        ][:5],
    }


def search_all_roles(
    *,
    exclude_original: bool = True,
    max_keep: int = 25,
) -> dict[str, Any]:
    exclude_map = {s: set(FS.LEXICA[s]) if exclude_original else set() for s in ORDER}
    con = connect()
    try:
        by = {}
        for sym in ORDER:
            by[sym] = query_role_candidates(
                sym, max_keep=max_keep, exclude=exclude_map[sym], con=con
            )
        return {"roles": by, "family_id": FS.FAMILY_ID, "original_lexica": FS.LEXICA}
    finally:
        con.close()
