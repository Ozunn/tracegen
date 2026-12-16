"""M5 a tre livelli distinti (esistenza / continuazioni / inevitabilita)."""
from __future__ import annotations

import itertools
from collections.abc import Callable

from mcheck.three_valued import TRUE


def m5_post_closure(occurrences: list[dict], closed_fn: Callable, min_len: int = 3) -> dict:
    ids = [o["occ_id"] for o in occurrences]
    form_of = {o["occ_id"]: o["form"] for o in occurrences}
    paths_first = 0
    paths_second = 0
    need_cont = 0
    ok_cont = 0
    samples = []
    for perm in itertools.permutations(ids):
        forms = [form_of[i] for i in perm]
        first = None
        for k in range(1, len(forms) + 1):
            if closed_fn(forms[:k]) == TRUE and k >= min_len:
                first = k
                break
        if first is None:
            continue
        paths_first += 1
        second = None
        for k in range(first + 1, len(forms) + 1):
            if closed_fn(forms[:k]) == TRUE and k >= min_len:
                second = k
                break
        if second is not None:
            paths_second += 1
            if len(samples) < 5:
                samples.append({"forms": forms, "first": first, "second": second})
        if first < len(forms):
            need_cont += 1
            if second is not None:
                ok_cont += 1
    exists = paths_second > 0
    all_cont = need_cont > 0 and ok_cont == need_cont
    inevitable = paths_first > 0 and paths_second == paths_first
    return {
        "M5_EXISTS_FURTHER_CLOSURE": exists,
        "M5_ALL_CONTINUATIONS_RECOVERABLE": all_cont,
        "M5_INEVITABLE_FURTHER_CLOSURE": inevitable,
        "M5_status": "M5_EXISTS_TRUE" if exists else "M5_EXISTS_FALSE",
        "paths_with_first": paths_first,
        "paths_with_second": paths_second,
        "continuations_needed": need_cont,
        "continuations_ok": ok_cont,
        "samples": samples,
        "note": "EXISTS != ALL != INEVITABLE",
    }
