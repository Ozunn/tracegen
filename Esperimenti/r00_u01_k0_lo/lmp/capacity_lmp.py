"""Limiti LMP_SPEC: D>=ceil(P*d/r); b=ceil(P*K/r); F>=D*b^(m-1)."""
from __future__ import annotations

import math


def ceil_div(a: int, b: int) -> int:
    return (a + b - 1) // b


def lmp_bounds(P: int, d: int, r: int, K: int = 1, m: int = 3) -> dict:
    """
    Premesse LMP_SPEC §7. Necessarie, non sufficienti.
    b = ceil(P*K/r)  [con r<=P; se r>P clamp a P nella pratica]
    F >= D_min * b^(m-1)
    """
    if min(P, d, r, K, m) <= 0:
        return {"status": "INVALID_PARAMS"}
    rr = min(r, P)
    D_min = ceil_div(P * d, rr)
    b = ceil_div(P * K, rr)
    F_min = D_min * (b ** (m - 1))
    return {
        "P": P,
        "d": d,
        "r": r,
        "r_effective": rr,
        "K": K,
        "m": m,
        "D_min_necessary": D_min,
        "b_alternatives_min": b,
        "F_min_necessary": F_min,
        "sufficient": False,
        "NOTE": (
            "F e' formulazioni distinte raggiungibili come prima chiusura; "
            "non equivale a significati distinti; non generare F frasi a mano"
        ),
        "proof_sketch": (
            "D>=ceil(P*d/r) per conteggio occorrenze; "
            "ogni contesto aperto richiede P*K uscite, ciascuna parola copre <=r pagine => b; "
            "da ogni inizio, alberi di profondita m-1 con branching >=b => F>=D*b^(m-1)"
        ),
    }


def example_spec() -> dict:
    """Esempio canonico LMP_SPEC: P=100 d=60 r=25 m=3."""
    k1 = lmp_bounds(100, 60, 25, 1, 3)
    k2 = lmp_bounds(100, 60, 25, 2, 3)
    return {
        "K1": k1,
        "K2": k2,
        "expect": {
            "D_min": 240,
            "K1_b": 4,
            "K1_F": 3840,
            "K2_b": 8,
            "K2_F": 15360,
        },
        "match": (
            k1["D_min_necessary"] == 240
            and k1["b_alternatives_min"] == 4
            and k1["F_min_necessary"] == 3840
            and k2["b_alternatives_min"] == 8
            and k2["F_min_necessary"] == 15360
        ),
    }


def independent_fixture_small() -> dict:
    """Fixture: P=4,d=2,r=2,K=1,m=3 => D>=4, b=2, F>=4*4=16."""
    b = lmp_bounds(4, 2, 2, 1, 3)
    ok = b["D_min_necessary"] == 4 and b["b_alternatives_min"] == 2 and b["F_min_necessary"] == 16
    return {"bounds": b, "PASS": ok}
