"""Primitive P3C 030: successori, prefissi, all-start, hitting set exact/heuristic."""
from __future__ import annotations

from collections import defaultdict


def build_successors(sentences: list[tuple[str, ...]]):
    nxt: dict[tuple[str, ...], set[str]] = defaultdict(set)
    closed = set(sentences)
    for s in sentences:
        for i in range(len(s)):
            nxt[tuple(s[:i])].add(s[i])
    return nxt, closed


def open_prefixes(nxt, closed) -> list[tuple[str, ...]]:
    return [p for p in nxt if p not in closed and nxt[p]]


def continuation_sets(sentences: list[tuple[str, ...]]) -> list[set[str]]:
    nxt, closed = build_successors(sentences)
    seen = set()
    out = []
    for pref in open_prefixes(nxt, closed):
        k = frozenset(nxt[pref])
        if k not in seen:
            seen.add(k)
            out.append(set(nxt[pref]))
    return out


def catalog_stats(sentences: list[tuple[str, ...]]) -> dict:
    nxt, closed = build_successors(sentences)
    forms = sorted({w for s in sentences for w in s})
    starts = sorted(nxt.get((), set()))
    opens = open_prefixes(nxt, closed)
    cont = continuation_sets(sentences)
    singletons = sorted({next(iter(s)) for s in cont if len(s) == 1})
    sing_not_start = [w for w in singletons if w not in set(starts)]
    # greedy hitting set (UPPER bound on minimum cover size)
    need = set(singletons)
    for s in cont:
        if not s.intersection(need):
            need.add(sorted(s)[0])
    return {
        "L": len(sentences),
        "D": len(forms),
        "starts_n": len(starts),
        "starts": starts,
        "open_prefixes_n": len(opens),
        "continuation_sets_n": len(cont),
        "S_n": len(singletons),
        "S_singletons": singletons,
        "S_not_start_n": len(sing_not_start),
        "S_not_start": sing_not_start,
        "M_UPPER_BOUND_greedy": len(need),
        "M_greedy_set": sorted(need),
        "forms": forms,
        "cont_sets": [sorted(s) for s in cont],
    }


def all_start_feasible(stats: dict) -> dict:
    """Se esiste singleton obbligatorio non-inizio => all-start + copertura impossibile."""
    blockers = stats["S_not_start"]
    return {
        "ALL_START_AND_FULL_COVER": "INFEASIBLE" if blockers else "UNKNOWN",
        "blockers_n": len(blockers),
        "blockers_sample": blockers[:40],
        "reason": (
            "singleton obbligatori non appartengono agli inizi validi: "
            "una pagina che li stampa viola all-start; una pagina che non li stampa "
            "lascia scoperto il prefisso singleton"
            if blockers else "nessun singleton fuori dagli inizi"
        ),
        "witness_prefix_example": None,
    }
