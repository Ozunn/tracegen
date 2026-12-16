"""Schede matematiche: metriche derivate dal catalogo (non punteggi arbitrari)."""
from __future__ import annotations

from collections import defaultdict


def build_trie(sentences: list[tuple[str, ...]]):
    nxt: dict[tuple[str, ...], set[str]] = defaultdict(set)
    closed = set(sentences)
    for s in sentences:
        for i in range(len(s)):
            nxt[tuple(s[:i])].add(s[i])
    return nxt, closed


def open_prefs(nxt, closed):
    return [p for p in nxt if p not in closed and nxt[p]]


def profiles_for_catalog(sentences: list[tuple[str, ...]]) -> dict:
    nxt, closed = build_trie(sentences)
    opens = open_prefs(nxt, closed)
    forms = sorted({w for s in sentences for w in s})
    starts = {s[0] for s in sentences}
    # concept id grezzo: formulazione stessa (non bag-of-words come "significato")
    by_start: dict[str, list[tuple[str, ...]]] = defaultdict(list)
    by_end: dict[str, list[tuple[str, ...]]] = defaultdict(list)
    for s in sentences:
        by_start[s[0]].append(s)
        by_end[s[-1]].append(s)

    cards = {}
    for w in forms:
        start_forms = by_start.get(w, [])
        end_forms = by_end.get(w, [])
        # middle: compare come non-prima e non-ultima in qualche s
        middle_n = sum(1 for s in sentences if w in s[1:-1])
        preds = sorted({s[i - 1] for s in sentences for i, x in enumerate(s) if x == w and i > 0})
        # successors = forme che seguono w in almeno una formulazione (dato reale)
        succs = sorted({
            s[i + 1]
            for s in sentences
            for i, x in enumerate(s)
            if x == w and i + 1 < len(s)
        })
        # contextual successors: per ogni prefisso aperto che ammette w
        ctx_succ = {}
        singleton_ctx = []
        bottleneck = []
        for pref in opens:
            if w in nxt[pref]:
                alts = sorted(nxt[pref])
                ctx_succ[" ".join(pref) if pref else "<ROOT>"] = alts
                if len(alts) == 1:
                    singleton_ctx.append(list(pref))
                if len(alts) <= 2:
                    bottleneck.append({"prefix": list(pref), "n": len(alts)})
        # required deps: se w e' unico successore di qualche prefisso, w e' obbligatorio
        required = [list(p) for p in opens if nxt[p] == {w}]
        cards[w] = {
            "form": w,
            "intrinsic_vs_catalog": "catalog_dependent",
            "start_paths": len(start_forms),
            "start_concepts": len(start_forms),  # 1 path = 1 formulazione; non sinonimi auto
            "start_successors": sorted({s[1] for s in start_forms if len(s) > 1}),
            "middle_paths": middle_n,
            "end_paths": len(end_forms),
            "end_concepts": len(end_forms),
            "predecessors": preds,
            "successors": succs,
            "contextual_successors": ctx_succ,
            "semantic_diversity": len({tuple(s) for s in start_forms + end_forms}),
            "grammatical_flexibility": None,  # riempito da scheda linguistica se disponibile
            "required_dependencies": required,
            "alternative_dependencies": [
                {"prefix": list(p), "alternatives": sorted(nxt[p])}
                for p in opens if w in nxt[p] and len(nxt[p]) > 1
            ],
            "singleton_contexts": singleton_ctx,
            "bottleneck_contexts": bottleneck[:20],
            "is_valid_start": w in starts,
            "minimum_required_frequency": None,  # da capacity.py
            "distribution_constraints": None,
        }
    cont_sets = []
    seen = set()
    for p in opens:
        k = frozenset(nxt[p])
        if k not in seen:
            seen.add(k)
            cont_sets.append(set(nxt[p]))
    return {
        "forms": forms,
        "starts": sorted(starts),
        "open_prefixes_n": len(opens),
        "continuation_sets_n": len(cont_sets),
        "singletons": sorted({next(iter(s)) for s in cont_sets if len(s) == 1}),
        "cards": cards,
        "cont_sets": [sorted(s) for s in cont_sets],
        "L": len(sentences),
        "D": len(forms),
    }
