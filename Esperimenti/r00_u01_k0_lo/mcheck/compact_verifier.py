"""Verificatore compatto prototipo: limiti dichiarati; NON sostituisce enum/verifier_v3."""
from __future__ import annotations

import math
from collections import deque
from collections.abc import Callable

from mcheck.analyze_k03 import editorial_gate
from mcheck.three_valued import FALSE, TRUE, UNKNOWN


def verify_m4_compact(forms: list[str], closed_fn: Callable, min_len: int = 3, max_states: int = 500000) -> dict:
    """
    Prototipo: BFS su (seq_forms, remaining_multiset, saw_unknown).
    Limite: seq resta ordinata — NON collassa permutazioni equivalenti.
    Ternario: UNKNOWN intermedio non prova M4_FALSE.
    Metriche distinte:
      first_closure_frontier_weight — peso alla prima chiusura
      complete_paths_covered_estimate — sum_w w*(N-k)! sulle prime chiusure
    """
    gated = editorial_gate(closed_fn, min_len)
    alphabet = sorted(set(forms))
    n = len(forms)
    start_rem = tuple(forms.count(a) for a in alphabet)
    q = deque([([], start_rem, 1, False)])  # seq, rem, weight, saw_unk
    seen = set()
    states = 0
    hard_fail = False
    unk_open = False
    B = 0
    frontier_w = 0
    complete_est = 0
    fail_w = 0
    while q:
        seq, rem, w, saw_unk = q.popleft()
        key = (tuple(seq), rem, saw_unk)
        if key in seen:
            continue
        seen.add(key)
        states += 1
        if states > max_states:
            return {
                "M4_status": "RESOURCE_LIMIT",
                "states_visited": states,
                "B": None,
                "limits": "prototype_not_full_reduction",
            }
        st = gated(seq) if seq else FALSE
        if st == TRUE:
            k = len(seq)
            frontier_w += w
            rem_left = sum(rem)
            complete_est += w * math.factorial(rem_left)
            B = max(B, k)
            continue
        if st == UNKNOWN:
            saw_unk = True
            unk_open = True
        if sum(rem) == 0:
            if saw_unk:
                unk_open = True
            else:
                hard_fail = True
                fail_w += w
            continue
        for i, a in enumerate(alphabet):
            if rem[i] <= 0:
                continue
            new_rem = list(rem)
            new_rem[i] -= 1
            q.append((seq + [a], tuple(new_rem), w * rem[i], saw_unk))

    if hard_fail and not unk_open:
        status = "M4_FALSE"
        b_out = None
    elif hard_fail and unk_open:
        # fallimenti certi e rami UNKNOWN: non forzare FALSE globale
        status = "M4_UNKNOWN"
        b_out = None
    elif unk_open and frontier_w == 0:
        status = "M4_UNKNOWN"
        b_out = None
    elif not hard_fail and frontier_w > 0 and not unk_open:
        status = "M4_TRUE"
        b_out = B
    elif not hard_fail and frontier_w > 0 and unk_open:
        status = "M4_UNKNOWN"
        b_out = None
    else:
        status = "M4_UNKNOWN"
        b_out = None

    return {
        "M4_status": status,
        "B": b_out,
        "states_visited": states,
        "first_closure_frontier_weight": frontier_w,
        "complete_paths_covered_estimate": complete_est,
        "paths_fail_weight": fail_w,
        "n_factorial": math.factorial(n),
        "method": "prototype_seq+rem+unk_BFS",
        "limits_declared": [
            "non riduce sequenze ordinate equivalenti",
            "non sostituisce verifier_v3/independent_enum",
            "complete_paths_covered_estimate usa (N-k)! sulle copie di fronte",
        ],
        "equivalence_claim": "parziale: forme indistinguibili solo via remaining counts",
    }
