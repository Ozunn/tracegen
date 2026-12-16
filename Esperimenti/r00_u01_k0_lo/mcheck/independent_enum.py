"""Enumeratore indipendente: tutte le permutazioni fisiche e prefissi (N piccoli)."""
from __future__ import annotations

import itertools
from collections.abc import Callable


def enumerate_p3(
    occurrences: list[dict],
    closed_fn: Callable[[list[str]], str],
    min_len: int = 3,
) -> dict:
    ids = [o["occ_id"] for o in occurrences]
    form_of = {o["occ_id"]: o["form"] for o in occurrences}
    n = len(ids)
    if n == 0:
        return {"M0": False, "M4": False, "paths": 0, "paths_with_closure": 0}

    paths_with = 0
    paths_without = 0
    first_closures = []
    adversarial = []
    B = 0
    for perm in itertools.permutations(ids):
        forms = [form_of[i] for i in perm]
        closed_at = None
        for k in range(min_len, n + 1):
            st = closed_fn(forms[:k])
            if st == "TRUE":
                closed_at = k
                first_closures.append(tuple(forms[:k]))
                break
            if st == "UNKNOWN":
                closed_at = "UNKNOWN"
                break
        if closed_at == "UNKNOWN":
            return {
                "M0": True,
                "M4": None,
                "EXISTS_CLOSE": None,
                "verification_status": "UNKNOWN",
                "note": "UNKNOWN closure encountered",
            }
        if closed_at is None:
            paths_without += 1
            adversarial.append(forms)
        else:
            paths_with += 1
            B = max(B, closed_at)

    total = paths_with + paths_without
    m4 = paths_without == 0 and total > 0
    return {
        "M0": len(ids) == len(set(ids)),
        "paths": total,
        "paths_with_closure": paths_with,
        "paths_without_closure": paths_without,
        "M4": m4,
        "EXISTS_CLOSE": paths_with > 0,
        "B": B if m4 else None,
        "first_closures_distinct": sorted({ " ".join(x) for x in first_closures }),
        "adversarial_sample": adversarial[:10],
        "verification_status": "SAT" if m4 else "COUNTEREXAMPLE_FOUND",
    }
