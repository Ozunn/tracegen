"""Verificatore esatto LO-02: EXISTS_CLOSE / ALL_PATHS_CLOSE / WORST_FIRST_CLOSE."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from mcheck.three_valued import FALSE, TRUE, UNKNOWN, and3, max_w, or3


@dataclass
class Eval:
    exists_close: str  # TRUE/FALSE/UNKNOWN
    all_paths_close: str
    worst_first_close: float | None  # None = infinito o sconosciuto se not all
    closed_now: bool
    reason: str = ""


def evaluate_state(
    forms: list[str],
    remaining_ids: frozenset[str],
    form_of: dict[str, str],
    closed_fn: Callable[[list[str]], str],
    legal_next: Callable[[frozenset[str], tuple[str, ...]], list[str]],
    seq_ids: tuple[str, ...],
    memo: dict,
    max_states: int,
    counters: dict,
) -> Eval:
    """closed_fn returns TRUE/FALSE/UNKNOWN for current forms."""
    counters["states"] = counters.get("states", 0) + 1
    if counters["states"] > max_states:
        return Eval(UNKNOWN, UNKNOWN, None, False, "TIMEOUT")

    key = (seq_ids, remaining_ids)
    if key in memo:
        return memo[key]

    status = closed_fn(forms)
    if status == TRUE:
        ev = Eval(TRUE, TRUE, 0.0, True, "CLOSED")
        memo[key] = ev
        return ev
    if status == UNKNOWN:
        # chiusura corrente ignota: non verde; propaga
        moves = legal_next(remaining_ids, seq_ids)
        if not moves:
            ev = Eval(UNKNOWN, UNKNOWN, None, False, "UNKNOWN_TERMINAL")
            memo[key] = ev
            return ev
        childs = []
        for oid in moves:
            nseq = seq_ids + (oid,)
            nforms = forms + [form_of[oid]]
            nleft = remaining_ids - {oid}
            childs.append(
                evaluate_state(nforms, nleft, form_of, closed_fn, legal_next, nseq, memo, max_states, counters)
            )
        e = or3([c.exists_close for c in childs] + [UNKNOWN])
        a = and3([c.all_paths_close for c in childs])
        # non dichiarare W finito se A non TRUE
        w = None
        if a == TRUE:
            ws = [c.worst_first_close for c in childs]
            mw = max_w(ws)
            w = None if mw is None else 1.0 + mw
        ev = Eval(e, a, w, False, "UNKNOWN_CURRENT")
        memo[key] = ev
        return ev

    # status FALSE: non chiuso ora
    moves = legal_next(remaining_ids, seq_ids)
    if not moves:
        ev = Eval(FALSE, FALSE, None, False, "DEAD_NO_MOVES")
        memo[key] = ev
        return ev

    childs = []
    for oid in moves:
        nseq = seq_ids + (oid,)
        nforms = forms + [form_of[oid]]
        nleft = remaining_ids - {oid}
        childs.append(
            evaluate_state(nforms, nleft, form_of, closed_fn, legal_next, nseq, memo, max_states, counters)
        )
    e = or3([c.exists_close for c in childs])
    a = and3([c.all_paths_close for c in childs])
    w = None
    if a == TRUE:
        ws = [c.worst_first_close for c in childs]
        mw = max_w(ws)
        w = None if mw is None else 1.0 + mw
    ev = Eval(e, a, w, False, "INTERNAL")
    memo[key] = ev
    return ev


def analyze_p3(
    occurrences: list[dict],
    closed_fn: Callable[[list[str]], str],
    max_states: int = 200000,
) -> dict:
    """P3: qualsiasi ID residuo selezionabile. Radice vuota inclusa."""
    # M0: ID unici
    ids = [o["occ_id"] for o in occurrences]
    if len(ids) != len(set(ids)):
        return {
            "M0": False,
            "M3": FALSE,
            "M4": FALSE,
            "EXISTS_CLOSE": FALSE,
            "ALL_PATHS_CLOSE": FALSE,
            "B": None,
            "reason": "duplicate_occ_id",
            "verification_status": "FAIL",
        }
    if not ids:
        return {
            "M0": False,
            "M3": FALSE,
            "M4": FALSE,
            "EXISTS_CLOSE": FALSE,
            "ALL_PATHS_CLOSE": FALSE,
            "B": None,
            "reason": "empty_config",
            "verification_status": "FAIL",
        }

    form_of = {o["occ_id"]: o["form"] for o in occurrences}
    left0 = frozenset(ids)

    def legal_next(remaining: frozenset[str], _seq: tuple[str, ...]) -> list[str]:
        return sorted(remaining)

    memo: dict = {}
    counters: dict = {}
    root = evaluate_state([], left0, form_of, closed_fn, legal_next, (), memo, max_states, counters)
    timed_out = counters.get("states", 0) > max_states

    m4 = root.all_paths_close == TRUE and not timed_out
    m3 = m4  # nel grafo finito senza riuso, M3 globale <=> M4 (LO-02)
    exists = root.exists_close
    B = root.worst_first_close if m4 else None

    status = "TIMEOUT" if timed_out else (
        "SAT" if m4 else ("COUNTEREXAMPLE_FOUND" if root.all_paths_close == FALSE else "UNKNOWN")
    )
    return {
        "M0": True,
        "EXISTS_CLOSE": exists,
        "ALL_PATHS_CLOSE": root.all_paths_close,
        "M3": m3 if root.all_paths_close != UNKNOWN else UNKNOWN,
        "M4": m4,
        "B": B,
        "states": counters.get("states", 0),
        "verification_status": status,
        "note": "B finito solo se ALL_PATHS_CLOSE=TRUE; None se M4 falso",
    }
