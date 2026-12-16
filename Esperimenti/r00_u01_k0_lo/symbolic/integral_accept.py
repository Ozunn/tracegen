"""Compatibilita' integrale: Accept == prodotto cartesiano dei lessici di famiglia."""
from __future__ import annotations

from typing import Any, Iterable

from symbolic.combinatorics import cartesian


def product_set(lexica: list[list[str]]) -> set[tuple[str, ...]]:
    return set(cartesian(lexica))


def normalize_accept(accept: Iterable[Iterable[str]]) -> set[tuple[str, ...]]:
    out: set[tuple[str, ...]] = set()
    for row in accept:
        out.add(tuple(row))
    return out


def integral_compatibility(
    accept: Iterable[Iterable[str]],
    lexica: list[list[str]],
) -> dict[str, Any]:
    """Uguaglianza di insiemi, non solo di cardinalita'."""
    a = normalize_accept(accept)
    p = product_set(lexica)
    return {
        "accept_n": len(a),
        "product_n": len(p),
        "counts_equal": len(a) == len(p),
        "sets_equal": a == p,
        "integral": a == p,
        "only_in_accept": sorted(" ".join(t) for t in (a - p))[:20],
        "only_in_product": sorted(" ".join(t) for t in (p - a))[:20],
        "rule": "compatibilita_integrale richiede Accept == prodotto cartesiano",
    }
