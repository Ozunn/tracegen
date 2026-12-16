"""Matrice sparsa CONTESTO × PAROLA SUCCESSIVA (non sola PAROLA×PAROLA)."""
from __future__ import annotations

from collections import defaultdict

from lexmath.math_profiles import build_trie, open_prefs


def build_context_matrix(sentences: list[tuple[str, ...]], thought_ids: list[str] | None = None) -> dict:
    nxt, closed = build_trie(sentences)
    opens = open_prefs(nxt, closed)
    # mappa formulazione -> id pensiero se fornito in ordine
    sent_to_ids: dict[tuple[str, ...], list[str]] = defaultdict(list)
    for i, s in enumerate(sentences):
        tid = (thought_ids[i] if thought_ids and i < len(thought_ids) else f"f{i}")
        sent_to_ids[s].append(tid)

    rows = []
    for pref in sorted(opens, key=lambda p: (len(p), p)):
        for w in sorted(nxt[pref]):
            # formulazioni che realizzano pref+w
            reachable = []
            for s, ids in sent_to_ids.items():
                if len(s) >= len(pref) + 1 and tuple(s[: len(pref)]) == pref and s[len(pref)] == w:
                    reachable.extend(ids)
            dist_close = None
            for s in sent_to_ids:
                if len(s) >= len(pref) + 1 and tuple(s[: len(pref)]) == pref and s[len(pref)] == w:
                    dist_close = len(s) - (len(pref) + 1)
                    break
            alts = sorted(nxt[pref])
            rows.append({
                "context": list(pref),
                "next_word": w,
                "alternatives_n": len(alts),
                "alternatives": alts,
                "reachable_thoughts": reachable[:20],
                "distance_to_closure_min": dist_close,
                "reading": "UNKNOWN",
                "sense": "UNKNOWN",
                "policy": "NOT_RUN",
                "derivation": "catalog_transition",
            })
    return {
        "matrix_type": "CONTEXT_x_NEXT_WORD",
        "rows_n": len(rows),
        "open_contexts_n": len(opens),
        "rows": rows,
        "NOTE": "celle = transizioni ammissibili reali; UNKNOWN non conta come validato",
    }
