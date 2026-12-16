"""Primitive P3C condivise: successori, analisi copertura, verifica."""
from __future__ import annotations

from collections import defaultdict


def build_successors(sentences: list[tuple[str, ...]]):
    nxt: dict[tuple[str, ...], set[str]] = defaultdict(set)
    closed = set(sentences)
    for s in sentences:
        for i in range(len(s)):
            nxt[tuple(s[:i])].add(s[i])
    return nxt, closed


def continuation_sets(sentences: list[tuple[str, ...]], include_closed: bool = False) -> list[set[str]]:
    nxt, closed = build_successors(sentences)
    out = []
    seen = set()
    for pref, succs in nxt.items():
        if (not include_closed) and pref in closed:
            continue
        if not succs:
            continue
        k = frozenset(succs)
        if k not in seen:
            seen.add(k)
            out.append(set(succs))
    return out


def coverage_stats(sentences: list[tuple[str, ...]]) -> dict:
    nxt, closed = build_successors(sentences)
    forms = sorted({w for s in sentences for w in s})
    starts = set(nxt.get((), set()))
    open_prefs = [p for p in nxt if p not in closed]
    cont = continuation_sets(sentences)
    singletons = sorted({next(iter(s)) for s in cont if len(s) == 1})
    # M = minimo hitting set grezzo: unione singleton + 1 per ogni set non coperto
    need = set(singletons)
    for s in cont:
        if not s.intersection(need):
            # aggiungi un rappresentante
            need.add(sorted(s)[0])
    return {
        "D": len(forms),
        "starts_n": len(starts),
        "open_prefixes_n": len(open_prefs),
        "continuation_sets_n": len(cont),
        "S_singletons": singletons,
        "S_n": len(singletons),
        "M_min_cover_heuristic": len(need),
        "M_set": sorted(need),
        "forms": forms,
    }


def page_covers(words: list[str], sentences: list[tuple[str, ...]]) -> bool:
    nxt, closed = build_successors(sentences)
    available = set(words)
    if len(words) != len(available):
        return False
    for w in words:
        if (w,) not in nxt:
            return False
    for pref, succs in nxt.items():
        if pref in closed:
            continue
        if not available.intersection(succs).difference(pref):
            return False
    return True


def verify_book_pages(pages: list[list[str]], sentences: list[tuple[str, ...]]) -> dict:
    nxt, closed = build_successors(sentences)
    failures = []
    layouts = [tuple(sorted(p)) for p in pages]
    for i, words in enumerate(pages):
        available = set(words)
        if len(words) != len(available):
            failures.append({"code": "INTERNAL_DUP", "page": i})
        for w in words:
            if (w,) not in nxt:
                failures.append({"code": "INVALID_START", "page": i, "word": w})
        for pref, succs in nxt.items():
            if pref in closed:
                continue
            if not available.intersection(succs).difference(pref):
                failures.append({
                    "code": "NO_CONTINUATION",
                    "page": i,
                    "prefix": list(pref),
                    "expected": sorted(succs),
                })
    return {
        "ok": len(failures) == 0,
        "failures_n": len(failures),
        "failures_sample": failures[:20],
        "n_pages": len(pages),
        "distinct_layouts": len(set(layouts)),
        "duplicate_pages": len(set(layouts)) < len(pages),
        "distinct_forms_global": len({w for p in pages for w in p}),
        "n_occ": sum(len(p) for p in pages),
    }
