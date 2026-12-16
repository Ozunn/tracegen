"""Limiti di capacita' necessari (non sufficienti) prima del solutore."""
from __future__ import annotations

import math


def ceil_div(a: int, b: int) -> int:
    return (a + b - 1) // b


def capacity_bounds(P: int, d: int, r: int, K: int = 1) -> dict:
    """
    D >= ceil(P*d/r)
    per ogni contesto: almeno ceil(P*K/min(r,P)) continuazioni differenti.
    """
    if P <= 0 or d <= 0 or r <= 0:
        return {"status": "INVALID_PARAMS"}
    D_min = ceil_div(P * d, r)
    alts_min = ceil_div(P * K, min(r, P))
    return {
        "P": P,
        "d": d,
        "r": r,
        "K": K,
        "occurrences": P * d,
        "D_min_necessary": D_min,
        "alternatives_per_open_context_min": alts_min,
        "example_note": (
            f"P={P}, r={r}: K=1 => {ceil_div(P, min(r, P))} alt; "
            f"K=2 => {ceil_div(2 * P, min(r, P))} alt; D_min={D_min}"
        ),
        "sufficient": False,
        "NOTE": "necessarie non sufficienti",
    }


def contexts_violating(cont_sets: list[list[str]], alts_min: int) -> list[dict]:
    bad = []
    for s in cont_sets:
        if len(s) < alts_min:
            bad.append({"successors": s, "n": len(s), "need": alts_min})
    return bad


def annotate_frequency_floors(cards: dict, P: int, r: int, K: int = 1) -> dict:
    """minimum_required_frequency: se forma e' singleton obbligatorio, floor = P (ogni pagina)."""
    alts_min = ceil_div(P * K, min(r, P))
    for w, c in cards.items():
        if c.get("required_dependencies"):
            # unica uscita di almeno un prefisso => deve stare su ogni pagina
            c["minimum_required_frequency"] = P
            c["distribution_constraints"] = {
                "reason": "singleton_continuation",
                "must_appear_on_every_page": True,
                "cap_r": r,
                "conflict_if_r_lt_P": r < P,
            }
        else:
            # lower bound grezzo: almeno ceil(P/alts) se partecipa a bottleneck
            c["minimum_required_frequency"] = None
            c["distribution_constraints"] = {
                "alts_min_global": alts_min,
                "cap_r": r,
            }
    return cards
