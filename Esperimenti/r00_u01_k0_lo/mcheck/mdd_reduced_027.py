"""Esperimento automa/MDD ridotto: fusione stati per linguaggio residuo equivalente."""
from __future__ import annotations

import json
import sys
import time
from collections import defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from expansion.closed_expand_025 import closed_expand  # noqa: E402
from mcheck.analyze_k03 import editorial_gate  # noqa: E402
from mcheck.mdd_trace import ClosureMDD  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402

OUT = ROOT / "results"


class PrefixTrie:
    """Trie del linguaggio chiuso (accettori)."""

    def __init__(self) -> None:
        self.next: dict[int, dict[str, int]] = {0: {}}
        self.accept: set[int] = set()
        self.n = 1

    def add(self, seq: tuple[str, ...]) -> None:
        s = 0
        for w in seq:
            if w not in self.next[s]:
                self.next[s][w] = self.n
                self.next[self.n] = {}
                self.n += 1
            s = self.next[s][w]
        self.accept.add(s)


def enumerate_closed(forms: list[str], gated, max_len: int) -> list[tuple[str, ...]]:
    out = []
    # senza ripetizione (come MDD precedente) per parita
    from itertools import permutations

    for n in range(3, max_len + 1):
        if len(forms) < n:
            continue
        for perm in permutations(forms, n):
            if gated(list(perm)) == TRUE:
                out.append(perm)
    return out


def minimize_dfa_from_language(seqs: list[tuple[str, ...]], alphabet: list[str]) -> dict:
    """Costruisce DFA del linguaggio prefisso-chiuso e minimizza (Hopcroft semplificato)."""
    trie = PrefixTrie()
    for s in seqs:
        trie.add(s)
    # completa: sink sink_id
    sink = trie.n
    trie.next[sink] = {a: sink for a in alphabet}
    trie.n += 1
    for s in list(trie.next.keys()):
        for a in alphabet:
            if a not in trie.next[s]:
                trie.next[s][a] = sink

    states = list(trie.next.keys())
    # partizione iniziale: accettanti vs no (sink non accettante)
    accept = set(trie.accept)
    non = [s for s in states if s not in accept]
    acc = [s for s in states if s in accept]
    parts = []
    if acc:
        parts.append(frozenset(acc))
    if non:
        parts.append(frozenset(non))

    changed = True
    while changed:
        changed = False
        new_parts = []
        for block in parts:
            # splita per firma di transizione verso blocchi
            buckets: dict[tuple, list[int]] = defaultdict(list)
            for s in block:
                sig = tuple(next(i for i, p in enumerate(parts) if trie.next[s][a] in p) for a in alphabet)
                buckets[sig].append(s)
            for group in buckets.values():
                new_parts.append(frozenset(group))
            if len(buckets) > 1:
                changed = True
        parts = new_parts

    # mappa stato -> rappresentante
    rep = {}
    for i, block in enumerate(parts):
        r = min(block)
        for s in block:
            rep[s] = r
    reduced_trans = {}
    for block in parts:
        r = min(block)
        reduced_trans[r] = {a: rep[trie.next[r][a]] for a in alphabet}
    return {
        "states_raw": len(states),
        "states_reduced": len(parts),
        "accepting_raw": len(accept),
        "accepting_reduced": sum(1 for b in parts if any(s in accept for s in b)),
        "reduction_ratio": round(len(parts) / max(len(states), 1), 4),
        "parts_n": len(parts),
    }


def parity_check(forms: list[str], gated, max_len: int, seqs: list[tuple[str, ...]]) -> dict:
    """Parita: ogni seq accettata dal predicato e' nel linguaggio enum; nessuna extra."""
    lang = set(seqs)
    # campione negativo
    from itertools import permutations

    neg = 0
    neg_ok = 0
    for n in range(3, max_len + 1):
        for perm in permutations(forms, n):
            if perm in lang:
                continue
            neg += 1
            if gated(list(perm)) != TRUE:
                neg_ok += 1
            if neg >= 200:
                break
        if neg >= 200:
            break
    pos_ok = all(gated(list(s)) == TRUE for s in seqs)
    return {
        "positive_all_TRUE": pos_ok,
        "negative_sample_n": neg,
        "negative_not_TRUE": neg_ok,
        "parity_ok": pos_ok and neg_ok == neg,
    }


def main() -> int:
    gated = editorial_gate(closed_expand, 3)
    hubs = [
        ["ascolta", "ancora", "dentro", "forse", "piano", "sempre"],
        ["ascolta", "ancora", "dentro", "forse", "lento", "oggi", "sempre"],
    ]
    rows = []
    for hub in hubs:
        t0 = time.perf_counter()
        seqs = enumerate_closed(hub, gated, max_len=len(hub))
        t_enum = time.perf_counter() - t0
        # baseline prefix-tree MDD
        mdd = ClosureMDD(hub, gated, 3, TRUE)
        base = mdd.stats()
        red = minimize_dfa_from_language(seqs, hub)
        par = parity_check(hub, gated, len(hub), seqs)
        rows.append({
            "hub": hub,
            "L_n": len(seqs),
            "enum_s": round(t_enum, 4),
            "prefix_tree_MDD_nodes": base["nodes"],
            "prefix_tree_note": "state_id=full_sequence — non MDD ridotto",
            "reduced_dfa": red,
            "parity": par,
            "effective_reduction": base["nodes"] > red["states_reduced"],
        })
    report = {
        "method": "trie + DFA residual minimization",
        "rows": rows,
        "claim": "Fusione solo se comportamento futuro equivalente; parita vs predicato esatto",
        "EDITORIALLY_APPROVED": False,
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "MDD_REDUCED_027.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "hubs": len(rows),
        "reductions": [
            {
                "hub_n": len(r["hub"]),
                "raw": r["reduced_dfa"]["states_raw"],
                "reduced": r["reduced_dfa"]["states_reduced"],
                "prefix_nodes": r["prefix_tree_MDD_nodes"],
                "parity": r["parity"]["parity_ok"],
            }
            for r in rows
        ],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
