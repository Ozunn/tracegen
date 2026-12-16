"""Esperimenti laboratorio S00: mai sovrascrivere CURRENT_BOOK."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from app.adapters.paths import LAB

SYM = LAB / "symbolic"
OUT = SYM / "out"
EXP_PATH = OUT / "LAB_EXPERIMENT.json"
CURRENT = LAB / "book_studio" / "bundles" / "CURRENT_BOOK.json"

# Limiti computazionali (materializzazione)
MAX_PRODUCT = 400
MAX_PAGE_SUBSETS = 500

ORDER = ("square", "triangle", "rhombus", "circle")

POS_PRESET: dict[str, list[str]] = {
    "square": ["meriti", "desideri", "cerchi"],
    "triangle": ["davvero", "ancora", "sempre"],
    "rhombus": ["nuove", "diverse", "migliori"],
    "circle": ["occasioni", "possibilità", "prospettive"],
}

NEG_PRESET: dict[str, list[str]] = {
    "square": ["meriti", "desideri", "cerchi"],
    "triangle": ["davvero", "ancora", "sempre"],
    "rhombus": ["nuovi", "tavolo", "mangia"],
    "circle": ["occasioni", "possibilità", "prospettive"],
}


def parse_lex_field(text: str) -> list[str]:
    """Compat: restituisce solo forme uniche (vedi parse_lex_field_report)."""
    return list(parse_lex_field_report(text)["unique"])


def parse_lex_field_report(text: str) -> dict[str, Any]:
    """Non elimina duplicati in silenzio: espone normalizzazione."""
    raw_parts: list[str] = []
    for raw in text.replace("\n", ",").split(","):
        w = raw.strip()
        if w:
            raw_parts.append(w)
    seen: set[str] = set()
    unique: list[str] = []
    dropped_dupes: list[str] = []
    for w in raw_parts:
        if w not in seen:
            seen.add(w)
            unique.append(w)
        else:
            dropped_dupes.append(w)
    return {
        "raw": raw_parts,
        "unique": unique,
        "dropped_duplicates": dropped_dupes,
        "had_duplicates": len(dropped_dupes) > 0,
        "normalization": (
            f"input={len(raw_parts)} unici={len(unique)} "
            f"duplicati_rimossi={dropped_dupes}"
            if dropped_dupes
            else f"input={len(raw_parts)} unici={len(unique)} (nessun duplicato)"
        ),
    }


def file_sha256(path: Path) -> str | None:
    if not path.is_file():
        return None
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def current_book_hash() -> str | None:
    return file_sha256(CURRENT)


def _level_bucket(trace: dict[str, Any]) -> dict[str, str]:
    return {
        "LAYOUT": "n/a",
        "SCHEMA": str((trace.get("schema_lock") or {}).get("status")),
        "MORFOSINTASSI": str((trace.get("morphosyntax") or {}).get("status")),
        "VALENZA": str((trace.get("valence") or {}).get("status")),
        "FAMIGLIA": str((trace.get("family") or {}).get("status")),
        "PERCORSO": str((trace.get("formal_path") or {}).get("status")),
        "QUALITA_EDITORIALE": str((trace.get("semantic_editorial") or {}).get("status")),
        "OVERALL": str(trace.get("overall_machine")),
    }


def _count_statuses(traces: list[dict[str, Any]]) -> dict[str, int]:
    c = {"PASS": 0, "FAIL": 0, "UNKNOWN": 0, "PARTIAL": 0, "OTHER": 0}
    for t in traces:
        st = str(t.get("overall_machine") or "")
        if st in {"PASS_MACHINE", "PASS_LINGUISTIC"}:
            c["PASS"] += 1
        elif st == "FAIL":
            c["FAIL"] += 1
        elif st == "PARTIAL":
            c["PARTIAL"] += 1
        elif "UNKNOWN" in st:
            c["UNKNOWN"] += 1
        else:
            c["OTHER"] += 1
    return c


def verify_experiment(
    lexica: dict[str, list[str]],
    *,
    d: int,
    r_max: int,
    pages_per_symbol: int | None = None,
    max_product: int = MAX_PRODUCT,
) -> dict[str, Any]:
    import sys

    if str(LAB) not in sys.path:
        sys.path.insert(0, str(LAB))
    from symbolic.combinatorics import cartesian, subsets
    from symbolic.integral_accept import integral_compatibility
    from symbolic.preflight import preflight_symbol
    from symbolic.verify_trace import verify_trace

    hash_before = current_book_hash()
    order = list(ORDER)
    family = {
        "symbols": order,
        "lexica": {s: list(lexica.get(s) or []) for s in order},
        # schema LOCK della famiglia di riferimento (non mutato globalmente)
        "lock": None,
    }
    reports: dict[str, Any] = {}
    reasons: list[str] = []
    layout_ok = True
    subsets_blocked = False
    for sym in order:
        vocab = list(lexica.get(sym) or [])
        n_distinct = len(set(vocab))
        est_sub = 0
        if n_distinct >= d:
            # stima C(n,d) senza materializzare se enorme
            from math import comb as mcomb

            est_sub = mcomb(n_distinct, d)
        if est_sub > MAX_PAGE_SUBSETS:
            pages: list[list[str]] = []
            subsets_blocked = True
            rep = preflight_symbol(vocab, pages, d=d, r_max=r_max)
            rep["subsets_blocked"] = True
            rep["subsets_estimate"] = est_sub
            rep["all_necessary_ok"] = False
            reasons.append(f"{sym}: sottoinsiemi pagina BLOCKED (stima={est_sub}>{MAX_PAGE_SUBSETS})")
        else:
            if pages_per_symbol is None:
                pages = [list(s) for s in subsets(vocab, d)] if n_distinct >= d else []
            else:
                all_sub = [list(s) for s in subsets(vocab, d)]
                pages = all_sub[:pages_per_symbol]
            rep = preflight_symbol(vocab, pages, d=d, r_max=r_max)
        reports[sym] = rep
        if not rep.get("all_necessary_ok"):
            layout_ok = False
            reasons.append(
                f"{sym}: LAYOUT fallito (N={rep.get('N')}, max_freq={rep.get('max_freq')}, "
                f"dup_vocab={rep.get('duplicate_vocab_entries')}, pages={rep.get('P_symbol')})"
            )

    sizes = [len(lexica.get(s) or []) for s in order]
    product_est = 1
    for n in sizes:
        product_est *= max(n, 0)

    verification_mode = "FULL"
    product: list[tuple[str, ...]] = []
    traces: list[dict[str, Any]] = []
    if product_est == 0:
        layout_ok = False
        reasons.append("prodotto vuoto: lessico dichiarato incompleto")
        verification_mode = "INVALID"
        ic = {
            "integral": False,
            "sets_equal": False,
            "accept_n": 0,
            "product_n": 0,
            "rule": "prodotto vuoto non valido",
            "note": "compatibilita formale su prodotto vuoto = FAIL",
        }
    elif product_est > max_product:
        verification_mode = "BLOCKED"
        ic = {
            "integral": None,
            "sets_equal": None,
            "accept_n": None,
            "product_n": product_est,
            "blocked": True,
            "rule": "limite computazionale: prodotto non materializzato",
            "note": (
                "Accept=prodotto costruibile non e' prova linguistica; "
                f"stima={product_est}>{max_product}"
            ),
        }
        reasons.append(f"verifica linguistica BLOCKED (prodotto stimato={product_est})")
    else:
        product = list(cartesian([lexica[s] for s in order]))
        # Compatibilita formale: Accept dichiarato = prodotto (qui Accept generato = prodotto)
        # NON e' prova linguistica.
        ic = integral_compatibility(product, [lexica[s] for s in order])
        ic = dict(ic)
        ic["note"] = (
            "compatibilita formale (Accept==prodotto); "
            "NON equivale a validita morfologica/editoriale"
        )
        ic["linguistic_proof"] = False
        for t in product:
            traces.append(verify_trace(list(t), list(order), family=family))

    counts = _count_statuses(traces)
    hard_fail = counts["FAIL"] > 0
    # semantic_editorial e' sempre UNKNOWN per design: non entra nel conteggio hard
    unknown_n = sum(
        1
        for t in traces
        if any(
            (t.get(k) or {}).get("status") == "UNKNOWN"
            for k in ("schema_lock", "morphosyntax", "valence", "family", "formal_path")
        )
    )
    # Controesempi: prime FAIL con motivazioni per livello
    counterexamples = []
    for t in traces:
        if t.get("overall_machine") == "FAIL":
            counterexamples.append(
                {
                    "surface": t.get("surface") or " ".join(t.get("words") or []),
                    "levels": _level_bucket(t),
                    "schema_reason": (t.get("schema_lock") or {}).get("reason")
                    or [
                        d.get("reason")
                        for d in ((t.get("schema_lock") or {}).get("details") or [])
                        if d.get("status") == "FAIL"
                    ],
                    "morph_reason": (t.get("morphosyntax") or {}).get("reason"),
                    "valence_reason": (t.get("valence") or {}).get("reason"),
                    "family_reason": (t.get("family") or {}).get("reason"),
                }
            )
        if len(counterexamples) >= 12:
            break

    linguistic_ok = (
        verification_mode == "FULL"
        and counts["FAIL"] == 0
        and counts["PASS"] == len(traces)
        and len(traces) > 0
    )
    formal_ok = bool(ic.get("integral")) if verification_mode == "FULL" else False
    # UNKNOWN non diventa PASS; FAIL hard impedisce OK globale
    ok = (
        layout_ok
        and not subsets_blocked
        and verification_mode == "FULL"
        and linguistic_ok
        and formal_ok
        and not hard_fail
    )
    human = (
        f"Configurazione {'OK' if ok else 'NON OK'} [{verification_mode}]. "
        f"LAYOUT={'si' if layout_ok else 'no'}. "
        f"Combinazioni={product_est}. Verificate={len(traces)}. "
        f"PASS={counts['PASS']} FAIL={counts['FAIL']} "
        f"PARTIAL={counts['PARTIAL']} UNKNOWN_levels~{unknown_n}. "
        f"Compatibilita formale={'si' if formal_ok else 'no/nd'} "
        f"(non prova linguistica). "
        + (" ".join(reasons) if reasons else "")
    )
    hash_after = current_book_hash()
    payload = {
        "ok": ok,
        "human": human,
        "d": d,
        "r_max": r_max,
        "lexica": lexica,
        "preflight": reports,
        "layout_ok": layout_ok,
        "integral_formal": ic,
        "product_n": product_est if verification_mode != "FULL" else len(product),
        "verification_mode": verification_mode,
        "counts": counts,
        "verified_n": len(traces),
        "unknown_level_traces_n": unknown_n,
        "counterexamples": counterexamples,
        "sample_traces": traces[:5],
        "all_traces": traces if len(traces) <= 81 else None,
        "levels_legend": [
            "LAYOUT",
            "SCHEMA",
            "MORFOSINTASSI",
            "VALENZA",
            "COMPATIBILITA_FORMALE",
            "QUALITA_EDITORIALE",
            "UNKNOWN",
        ],
        "touches_current_book": False,
        "current_hash_before": hash_before,
        "current_hash_after": hash_after,
        "current_unchanged": hash_before == hash_after,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    EXP_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return payload


# Re-export I/O annotazioni (modulo dedicato, limite 399 righe)
from app.services.editorial_io import (  # noqa: E402
    EDITORIAL_SCALE,
    load_editorial,
    merge_editorial,
    save_editorial,
    validate_editorial_row,
)
