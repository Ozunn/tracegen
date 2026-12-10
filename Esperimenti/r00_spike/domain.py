"""Dominio G0: percorsi, conteggi, wrap, assenza di vicoli ciechi."""
from __future__ import annotations

from itertools import product
from typing import Dict, Iterable, List, Sequence, Tuple

PageWords = Sequence[str]
Banks = Sequence[PageWords]


def page_ids(start: int, direction: int, length: int, n: int, circular: bool) -> Tuple[int, ...]:
    ids = []
    for j in range(length):
        idx = start + direction * j
        if circular:
            ids.append(idx % n)
        else:
            if idx < 0 or idx >= n:
                return tuple()
            ids.append(idx)
    return tuple(ids)


def expected_count(banks: Banks, lengths: Iterable[int], circular: bool) -> int:
    n = len(banks)
    total = 0
    for k in lengths:
        if k < 2:
            continue
        for start in range(n):
            for d in (1, -1):
                ids = page_ids(start, d, k, n, circular)
                if not ids:
                    continue
                if len(set(ids)) != len(ids):
                    continue
                prod = 1
                for i in ids:
                    prod *= len(banks[i])
                total += prod
    return total


def enumerate_paths(
    banks: Banks,
    lengths: Iterable[int],
    circular: bool,
) -> Iterable[Tuple[Tuple[int, ...], Tuple[str, ...], int, int]]:
    n = len(banks)
    for k in lengths:
        if k < 2:
            continue
        for start in range(n):
            for d in (1, -1):
                ids = page_ids(start, d, k, n, circular)
                if not ids or len(set(ids)) != len(ids):
                    continue
                for words in product(*(banks[i] for i in ids)):
                    yield ids, words, start, d


def formula_circular_uniform(n: int, w: int, lengths: Sequence[int]) -> int:
    """C = 2N * sum_{k in K} W^k for uniform W, circular, k<=N, no revisit."""
    return 2 * n * sum(w ** k for k in lengths if 2 <= k <= n)


def reachable_closures(
    n: int,
    start: int,
    direction: int,
    lengths: Sequence[int],
    circular: bool,
) -> List[int]:
    out = []
    for k in lengths:
        ids = page_ids(start, direction, k, n, circular)
        if ids and len(set(ids)) == len(ids):
            out.append(k)
    return out


def no_dead_end(
    n: int,
    lengths: Sequence[int],
    circular: bool,
    min_k: int = 2,
) -> Dict[str, object]:
    """Ogni (s,d) ha almeno una chiusura; ogni prefisso < max chiusura e estendibile."""
    failures = []
    for start in range(n):
        for d in (1, -1):
            ks = reachable_closures(n, start, d, lengths, circular)
            if not ks:
                failures.append({"start": start, "dir": d, "reason": "no_closure"})
                continue
            max_k = max(ks)
            for pref in range(1, max_k):
                if pref < min_k:
                    # Prefisso sotto minimo: deve poter continuare fino a una chiusura.
                    cont = [k for k in ks if k > pref]
                    if not cont:
                        failures.append(
                            {
                                "start": start,
                                "dir": d,
                                "prefix": pref,
                                "reason": "prefix_not_extendable",
                            }
                        )
                else:
                    # Prefisso >= minimo: o e gia chiusura, o deve estendersi.
                    if pref not in ks:
                        cont = [k for k in ks if k > pref]
                        if not cont:
                            failures.append(
                                {
                                    "start": start,
                                    "dir": d,
                                    "prefix": pref,
                                    "reason": "stuck_prefix",
                                }
                            )
    return {"ok": not failures, "failures": failures}


def reverse_closure_ok(
    n: int,
    lengths: Sequence[int],
    circular: bool,
) -> Dict[str, object]:
    """k in K(s,d) implica k in K(end, -d)."""
    missing = []
    for start in range(n):
        for d in (1, -1):
            for k in reachable_closures(n, start, d, lengths, circular):
                ids = page_ids(start, d, k, n, circular)
                end = ids[-1]
                rev = reachable_closures(n, end, -d, lengths, circular)
                if k not in rev:
                    missing.append({"start": start, "dir": d, "k": k, "end": end})
    return {"ok": not missing, "missing": missing}
