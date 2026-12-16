"""Combinatoria pagine e prodotto cartesiano."""
from __future__ import annotations

import itertools
import math
from typing import Iterable


def comb(n: int, k: int) -> int:
    if k < 0 or k > n:
        return 0
    return math.comb(n, k)


def subsets(items: list[str], k: int) -> list[tuple[str, ...]]:
    return [tuple(sorted(s)) for s in itertools.combinations(sorted(items), k)]


def cartesian(lexica: list[list[str]]) -> list[tuple[str, ...]]:
    return list(itertools.product(*lexica))


def jaccard(a: Iterable[str], b: Iterable[str]) -> float:
    sa, sb = set(a), set(b)
    if not sa and not sb:
        return 1.0
    u = sa | sb
    return len(sa & sb) / len(u) if u else 0.0


def page_set_key(forms: Iterable[str]) -> tuple[str, ...]:
    """Unicita' lessicale = insieme ordinato, ignora ordine grafico."""
    return tuple(sorted(forms))
