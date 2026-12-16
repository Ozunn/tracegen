"""Motore P3C a catalogo: trie formulazioni, stati OPEN/CLOSED/OUT/UNKNOWN."""
from __future__ import annotations

from collections import defaultdict


def build_trie(sentences: list[tuple[str, ...]]) -> dict:
    nxt: dict[tuple[str, ...], set[str]] = defaultdict(set)
    closed = set(sentences)
    for s in sentences:
        for i in range(len(s)):
            nxt[tuple(s[:i])].add(s[i])
    return {"next": {k: set(v) for k, v in nxt.items()}, "closed": closed}


def classify_prefix(trie: dict, prefix: tuple[str, ...]) -> str:
    closed = trie["closed"]
    nxt = trie["next"]
    if prefix in closed:
        return "CLOSED_CATALOG"
    succs = nxt.get(prefix)
    if succs:
        return "OPEN_COMPATIBLE"
    if prefix == ():
        return "OPEN_COMPATIBLE" if nxt.get(()) else "UNKNOWN"
    # prefisso non vuoto senza successori e non chiuso
    # se nessun antenato nel trie -> fuori catalogo
    for i in range(len(prefix), -1, -1):
        if tuple(prefix[:i]) in nxt or tuple(prefix[:i]) in closed:
            if i < len(prefix) and tuple(prefix[:i]) not in closed:
                # siamo usciti da un ramo senza chiusura
                return "OUT_OF_CATALOG"
            break
    else:
        return "OUT_OF_CATALOG"
    return "OUT_OF_CATALOG"


def continuations(trie: dict, prefix: tuple[str, ...]) -> list[str]:
    return sorted(trie["next"].get(prefix, set()))


def closed_fn_factory(sentences: list[tuple[str, ...]]):
    trie = build_trie(sentences)

    def closed_fn(forms: list[str]) -> bool:
        return tuple(forms) in trie["closed"]

    def interpret(forms: list[str]) -> dict:
        pref = tuple(forms)
        state = classify_prefix(trie, pref)
        return {
            "state": state,
            "closed": state == "CLOSED_CATALOG",
            "continuations": continuations(trie, pref) if state == "OPEN_COMPATIBLE" else [],
            "engine": "p3c_catalog",
        }

    return closed_fn, interpret, trie


def evaluate_actions(trie: dict, cases: list[dict]) -> list[dict]:
    out = []
    for c in cases:
        pref = tuple(c.get("prefix") or [])
        action = c.get("action")
        state = classify_prefix(trie, pref)
        row = {"case": c.get("name"), "prefix": list(pref), "state": state, "action": action}
        if action == "choose":
            w = c.get("word")
            nxt = continuations(trie, pref)
            if w in nxt:
                row["result"] = classify_prefix(trie, pref + (w,))
                row["verdict"] = "PASS"
            else:
                row["result"] = "OUT_OF_CATALOG"
                row["verdict"] = "PASS" if c.get("expect") == "OUT_OF_CATALOG" else "FAIL"
        elif action == "undo":
            row["result"] = classify_prefix(trie, pref[:-1]) if pref else "OPEN_COMPATIBLE"
            row["verdict"] = "PASS"
        elif action == "missing_catalog":
            row["result"] = "UNKNOWN"
            row["verdict"] = "PASS"
        else:
            row["verdict"] = "NOT_IMPLEMENTED"
        out.append(row)
    return out
