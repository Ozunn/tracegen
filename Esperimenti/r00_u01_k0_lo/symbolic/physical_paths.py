"""Enumerazione percorsi fisici (occorrenze) sul libro simbolico."""
from __future__ import annotations

import itertools
from typing import Any

from symbolic import family_spec as FS


def occs_by_symbol(pages: list[dict]) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {s: [] for s in FS.SYMBOLS}
    for p in pages:
        sym = p.get("symbol")
        if sym in out:
            for o in p.get("occurrences") or []:
                oo = dict(o)
                oo.setdefault("symbol", sym)
                oo.setdefault("page_id", p.get("page_id"))
                out[sym].append(oo)
    return out


def enumerate_physical_paths(pages: list[dict]) -> list[tuple[dict, ...]]:
    by = occs_by_symbol(pages)
    pools = [by[s] for s in FS.SYMBOLS]
    return list(itertools.product(*pools))


def evaluate_physical_path(path: tuple[dict, ...]) -> dict[str, Any]:
    """CLOSED se ordine simboli corretto e 4 occ distinte."""
    symbols = [o.get("symbol") for o in path]
    ok_order = symbols == list(FS.SYMBOLS)
    occ_ids = [o.get("occ_id") for o in path]
    ok_distinct = len(occ_ids) == len(set(occ_ids))
    words = [o.get("form") for o in path]
    closed = ok_order and ok_distinct and len(path) == 4
    return {
        "symbols": symbols,
        "occ_ids": occ_ids,
        "words": words,
        "surface": " ".join(str(w) for w in words),
        "CLOSED": closed,
        "dead_end": not closed,
    }


def audit_all_physical(pages: list[dict]) -> dict[str, Any]:
    paths = enumerate_physical_paths(pages)
    rows = [evaluate_physical_path(p) for p in paths]
    closed_n = sum(1 for r in rows if r["CLOSED"])
    return {
        "n_paths": len(paths),
        "closed_n": closed_n,
        "all_closed": closed_n == len(paths) and len(paths) > 0,
        "dead_ends": len(paths) - closed_n,
        "expected_n": 6 ** 4,  # 4 simboli × 6 occ ciascuno (3 pagine × 2)
    }
