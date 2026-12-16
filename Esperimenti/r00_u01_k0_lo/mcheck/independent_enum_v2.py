"""Enumeratore indipendente: EXISTS_CLOSE onesto; B_kind; min_len condiviso."""
from __future__ import annotations

import itertools
from collections.abc import Callable

from mcheck.three_valued import FALSE, TRUE, UNKNOWN


def enumerate_p3(
    occurrences: list[dict],
    closed_fn: Callable[[list[str]], str],
    min_len: int = 3,
) -> dict:
    ids = [o["occ_id"] for o in occurrences]
    form_of = {o["occ_id"]: o["form"] for o in occurrences}
    n = len(ids)
    if n == 0:
        return {"M0": False, "M4_status": "M4_FALSE", "paths": 0, "EXISTS_CLOSE": FALSE, "B": None, "B_kind": "UNKNOWN"}

    paths_with = 0
    paths_without = 0
    paths_unknown = 0
    adversarial = []
    B = 0
    unk_before_true = False
    for perm in itertools.permutations(ids):
        forms = [form_of[i] for i in perm]
        closed_at = None
        saw_unknown = False
        for k in range(1, n + 1):
            st = closed_fn(forms[:k])
            if st == UNKNOWN:
                saw_unknown = True
            if st == TRUE and k >= min_len:
                closed_at = k
                if saw_unknown:
                    unk_before_true = True
                break
            if st == TRUE and k < min_len:
                continue
        if closed_at is not None:
            paths_with += 1
            B = max(B, closed_at)
        elif saw_unknown:
            paths_unknown += 1
        else:
            paths_without += 1
            adversarial.append(forms)

    total = paths_with + paths_without + paths_unknown
    if paths_without > 0:
        m4_status = "M4_FALSE"
    elif paths_unknown > 0:
        m4_status = "M4_UNKNOWN"
    elif paths_with == total and total > 0:
        m4_status = "M4_TRUE"
    else:
        m4_status = "M4_UNKNOWN"

    # EXISTS_CLOSE: UNKNOWN non dimostra esistenza
    if paths_with > 0:
        exists = TRUE
    elif paths_without == total:
        exists = FALSE
    else:
        exists = UNKNOWN

    if m4_status == "M4_TRUE":
        b_kind = "CERTIFIED_UPPER_BOUND" if unk_before_true else "EXACT"
        b_val = B
    else:
        b_kind = "UNKNOWN"
        b_val = None

    return {
        "M0": len(ids) == len(set(ids)),
        "paths": total,
        "paths_with_closure": paths_with,
        "paths_without_closure": paths_without,
        "paths_unknown": paths_unknown,
        "M4_status": m4_status,
        "M4": m4_status == "M4_TRUE",
        "EXISTS_CLOSE": exists,
        "B": b_val,
        "B_kind": b_kind,
        "adversarial_sample": adversarial[:10],
        "verification_status": {
            "M4_TRUE": "SAT",
            "M4_FALSE": "COUNTEREXAMPLE_FOUND",
            "M4_UNKNOWN": "UNKNOWN",
        }[m4_status],
        "min_len": min_len,
    }
