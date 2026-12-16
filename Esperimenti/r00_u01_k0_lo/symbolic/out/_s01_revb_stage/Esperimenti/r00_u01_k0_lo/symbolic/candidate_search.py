"""Ricerca candidati Morph-it: guidata (A) vs autonoma (B)."""
from __future__ import annotations

import re
import time
from itertools import product as iproduct
from typing import Any, Literal

from symbolic import family_spec as FS
from symbolic.morph_lock import connect, lock_word, resolve_db
from symbolic.morph_tags import ROLE_SPECS, sql_patterns_for_role
from symbolic.verify_trace import verify_trace

Mode = Literal["guided", "autonomous"]

_RE_OK = re.compile(r"^[A-Za-zÀ-ÖØ-öø-ÿ']+$")
_BLACK_SUB = ("ndranghet", "mafia", "camorr", "drog", "porno", "http", "www")
ORDER = list(FS.SYMBOLS)
MAX_CROSS = 400

# Solo modalita' GUIDATA (A). Gate automatico usa autonomous (B).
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


def _rank_key(c: dict[str, Any]) -> tuple:
    """Criteri generali documentati (no liste di parole attese)."""
    matched = c.get("matched_readings") or []
    poly = int(c.get("readings_n") or 99)
    return (
        1 if c.get("unusual") else 0,
        poly,  # meno polisemia prima
        len(c.get("form") or ""),
        len(c.get("lemma") or ""),
        (c.get("form") or "").lower(),
    )


def _matched_summary(lock_res: dict) -> list[dict]:
    out = []
    for m in lock_res.get("matched") or []:
        out.append(
            {
                "lemma": m.get("lemma"),
                "tag": m.get("tag"),
                "parsed": m.get("parsed"),
            }
        )
    return out


def query_role_candidates(
    symbol: str,
    *,
    mode: Mode = "autonomous",
    limit_scan: int = 2500,
    max_keep: int = 40,
    exclude: set[str] | None = None,
    con=None,
) -> dict[str, Any]:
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
        if mode == "guided":
            for form in SEED_FORMS.get(symbol) or ():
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
        # scansione deterministica ORDER BY form
        for pat in patterns:
            if pat == "ADV":
                sql = (
                    "SELECT form, lemma, tag FROM morph WHERE tag = ? "
                    "ORDER BY form COLLATE NOCASE LIMIT ?"
                )
                rows = con.execute(sql, (pat, limit_scan)).fetchall()
            else:
                sql = (
                    "SELECT form, lemma, tag FROM morph WHERE tag = ? OR tag LIKE ? "
                    "ORDER BY form COLLATE NOCASE LIMIT ?"
                )
                rows = con.execute(sql, (pat, pat + "+%", limit_scan)).fetchall()
            for form, lemma, tag in rows:
                if form in seen:
                    continue
                seen.add(form)
                initial.append(
                    {
                        "form": form,
                        "lemma": lemma,
                        "tag": tag,
                        "via": "tag_scan_ordered",
                    }
                )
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
            r = lock_word(row["form"], FS.LOCK[symbol], con, symbol=symbol)
            matched = _matched_summary(r)
            entry = {
                **row,
                "lock_status": r["status"],
                "matched_n": len(matched),
                "matched_readings": matched,
                "readings_n": r.get("readings_n"),
                # non usare il primo tag grezzo come prova di ruolo
                "pertinent_tag": (matched[0]["tag"] if matched else None),
                "source": "morphit_048",
                "db": db_path,
                "role_spec": ROLE_SPECS.get(symbol),
                "mode": mode,
            }
            if r["status"] == "PASS":
                verified.append(entry)
            elif r["status"] == "UNKNOWN":
                unknown.append(entry)
            else:
                incompatible.append(entry)
        verified.sort(key=_rank_key)
        kept = verified[:max_keep]
        return {
            "symbol": symbol,
            "mode": mode,
            "role": ROLE_SPECS.get(symbol),
            "metrics": {
                "initial": len(initial),
                "filtered": len(filtered),
                "verified": len(verified),
                "incompatible": len(incompatible),
                "unknown": len(unknown),
                "kept": len(kept),
                "seconds": round(time.perf_counter() - t0, 3),
                "db": db_path,
                "ordering": "ORDER BY form COLLATE NOCASE",
                "ranking": "unusual,polysemy,len(form),len(lemma),alpha",
            },
            "candidates": kept,
            "incompatible_sample": incompatible[:8],
            "unknown_sample": unknown[:5],
            "filters_doc": [
                "mode guided|autonomous",
                "autonomous: no SEED_FORMS / no word prefs",
                "surface 4-16 alpha",
                "lucchetto strutturato; matched_readings pertinenti",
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
    """Prodotto reale nuova forma × lessici altrui completi (niente [:3])."""
    lex = {k: list(v) for k, v in (base_lexica or FS.LEXICA).items()}
    if form not in lex[symbol]:
        lex[symbol] = list(lex[symbol]) + [form]
    pools = []
    for s in ORDER:
        if s == symbol:
            pools.append([form])
        else:
            pools.append(list(lex[s]))  # completo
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
            "note": "non dichiarare compatible=True senza verifica esaustiva",
        }
    family = {"symbols": ORDER, "lexica": lex, "lock": FS.LOCK}
    traces = [
        verify_trace(list(t), list(ORDER), family=family) for t in iproduct(*pools)
    ]
    n_pass = sum(1 for t in traces if t.get("overall_machine") == "PASS_MACHINE")
    n_fail = sum(1 for t in traces if t.get("overall_machine") == "FAIL")
    return {
        "symbol": symbol,
        "form": form,
        "combos_checked": len(traces),
        "combos_total_theoretical": theoretical,
        "pass": n_pass,
        "fail": n_fail,
        "other": len(traces) - n_pass - n_fail,
        "compatible": n_fail == 0 and n_pass == len(traces) and len(traces) > 0,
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
) -> dict[str, Any]:
    exclude_map = {s: set(FS.LEXICA[s]) if exclude_original else set() for s in ORDER}
    con = connect()
    try:
        by = {
            sym: query_role_candidates(
                sym, mode=mode, max_keep=max_keep, exclude=exclude_map[sym], con=con
            )
            for sym in ORDER
        }
        return {
            "mode": mode,
            "roles": by,
            "family_id": FS.FAMILY_ID,
            "original_lexica": FS.LEXICA,
        }
    finally:
        con.close()
