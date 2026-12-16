"""Valutazione percorso simbolico (SYMBOLIC_PATH) — senza filtro lessicale nascosto."""
from __future__ import annotations

from typing import Any

SYMBOL_ORDER = ("square", "triangle", "rhombus", "circle")

NOT_EVALUATED = "NOT_EVALUATED"
CLOSED = "CLOSED"
OPEN = "OPEN"
DEAD = "DEAD"
UNKNOWN = "UNKNOWN"


def is_symbolic(bundle: dict) -> bool:
    tags = set(bundle.get("tags") or [])
    return (bundle.get("profile") or "") == "SYMBOLIC_PATH" or "symbolic" in tags


def page_symbol(bundle: dict, page_id: str) -> str | None:
    for p in bundle.get("pages") or []:
        if p.get("page_id") == page_id:
            return p.get("symbol")
    return None


def expected_next_symbol(seq: list[dict]) -> str | None:
    if len(seq) >= len(SYMBOL_ORDER):
        return None
    return SYMBOL_ORDER[len(seq)]


def legal_next_symbolic(bundle: dict, used: set[str], seq: list[dict]) -> list[dict]:
    """Solo pagine del simbolo successivo; tutte le parole di quelle pagine restano selezionabili."""
    exp = expected_next_symbol(seq)
    if exp is None:
        return []
    out = []
    for p in bundle.get("pages") or []:
        if p.get("symbol") != exp:
            continue
        for o in p.get("occurrences") or []:
            if o["occ_id"] in used:
                continue
            oo = dict(o)
            oo.setdefault("page_id", p["page_id"])
            oo.setdefault("symbol", p.get("symbol"))
            out.append(oo)
    return out


def evaluate_symbolic(bundle: dict, used: set[str], seq: list[dict]) -> dict[str, Any]:
    forms = [x["form"] for x in seq]
    closed = set(bundle.get("closed_surfaces") or [])
    surface = " ".join(forms)
    if not forms:
        return {
            "status": NOT_EVALUATED,
            "first_close": False,
            "interpretation": None,
            "engine": "symbolic_path",
            "engine_id": "symbolic_path",
            "meta": {"family_id": bundle.get("family_id"), "next_symbol": SYMBOL_ORDER[0]},
            "next_symbol": SYMBOL_ORDER[0],
        }
    # percorso simboli
    got = []
    for step in seq:
        sym = step.get("symbol") or page_symbol(bundle, step.get("page_id") or "")
        got.append(sym)
    path_ok = got == list(SYMBOL_ORDER[: len(got)])
    if surface in closed and len(forms) == 4 and path_ok:
        return {
            "status": CLOSED,
            "first_close": True,
            "interpretation": {"surface": surface, "in_product": True},
            "engine": "symbolic_path",
            "engine_id": "symbolic_path",
            "meta": {"family_status": bundle.get("family_status")},
            "recoverable": True,
            "next_symbol": None,
        }
    nxt = legal_next_symbolic(bundle, used, seq)
    if not path_ok:
        return {
            "status": DEAD,
            "first_close": False,
            "interpretation": {"reason": "symbol_order", "got": got},
            "engine": "symbolic_path",
            "engine_id": "symbolic_path",
            "meta": {},
            "recoverable": False,
            "next_symbol": expected_next_symbol(seq),
        }
    if len(forms) < 4 and nxt:
        # prefisso del prodotto?
        pref_ok = any(s.startswith(surface + " ") for s in closed)
        return {
            "status": OPEN if pref_ok else UNKNOWN,
            "first_close": False,
            "interpretation": {"prefix": surface, "prefix_of_product": pref_ok},
            "engine": "symbolic_path",
            "engine_id": "symbolic_path",
            "meta": {},
            "recoverable": bool(nxt),
            "next_symbol": expected_next_symbol(seq),
        }
    if len(forms) == 4 and surface not in closed:
        return {
            "status": DEAD,
            "first_close": False,
            "interpretation": {"reason": "not_in_product"},
            "engine": "symbolic_path",
            "engine_id": "symbolic_path",
            "meta": {},
            "recoverable": False,
            "next_symbol": None,
        }
    return {
        "status": DEAD if not nxt else UNKNOWN,
        "first_close": False,
        "interpretation": None,
        "engine": "symbolic_path",
        "engine_id": "symbolic_path",
        "meta": {},
        "recoverable": bool(nxt),
        "next_symbol": expected_next_symbol(seq),
    }
