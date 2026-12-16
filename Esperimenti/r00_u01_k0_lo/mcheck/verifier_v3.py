"""Verificatore K0.2 — UNKNOWN non convertito in FALSE (PROMPT 015)."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from mcheck.three_valued import FALSE, TRUE, UNKNOWN, and3, max_w, or3


@dataclass
class Eval:
    exists_close: str
    all_paths_close: str
    worst_first_close: float | None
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

    moves = legal_next(remaining_ids, seq_ids)

    if status == UNKNOWN:
        if not moves:
            # terminale sconosciuto: non e' controesempio dimostrato
            ev = Eval(UNKNOWN, UNKNOWN, None, False, "UNKNOWN_TERMINAL")
            memo[key] = ev
            return ev
        childs = [
            evaluate_state(
                forms + [form_of[oid]],
                remaining_ids - {oid},
                form_of,
                closed_fn,
                legal_next,
                seq_ids + (oid,),
                memo,
                max_states,
                counters,
            )
            for oid in moves
        ]
        e = or3([UNKNOWN] + [c.exists_close for c in childs])
        raw_a = and3([c.all_paths_close for c in childs])
        # se un figlio fallisce, lo stato corrente potrebbe comunque essere CLOSED
        if raw_a == TRUE:
            a = TRUE
            ws = [c.worst_first_close for c in childs]
            mw = max_w(ws)
            w = None if mw is None else 1.0 + mw
        else:
            a = UNKNOWN
            w = None
        ev = Eval(e, a, w, False, "UNKNOWN_CURRENT")
        memo[key] = ev
        return ev

    # FALSE: non chiuso ora
    if not moves:
        ev = Eval(FALSE, FALSE, None, False, "DEAD_NO_MOVES")
        memo[key] = ev
        return ev
    childs = [
        evaluate_state(
            forms + [form_of[oid]],
            remaining_ids - {oid},
            form_of,
            closed_fn,
            legal_next,
            seq_ids + (oid,),
            memo,
            max_states,
            counters,
        )
        for oid in moves
    ]
    e = or3([c.exists_close for c in childs])
    a = and3([c.all_paths_close for c in childs])
    w = None
    if a == TRUE:
        mw = max_w([c.worst_first_close for c in childs])
        w = None if mw is None else 1.0 + mw
    ev = Eval(e, a, w, False, "INTERNAL")
    memo[key] = ev
    return ev


def m4_label(all_paths: str, timed_out: bool) -> str:
    if timed_out and all_paths != FALSE:
        return "TIMEOUT"
    if all_paths == TRUE:
        return "M4_TRUE"
    if all_paths == FALSE:
        return "M4_FALSE"
    return "M4_UNKNOWN"


def analyze_p3(
    occurrences: list[dict],
    closed_fn: Callable[[list[str]], str],
    max_states: int = 200000,
) -> dict:
    ids = [o["occ_id"] for o in occurrences]
    if len(ids) != len(set(ids)):
        return {
            "M0": False,
            "M4_status": "M4_FALSE",
            "EXISTS_CLOSE": FALSE,
            "ALL_PATHS_CLOSE": FALSE,
            "B": None,
            "verification_status": "FAIL",
            "reason": "duplicate_occ_id",
        }
    if not ids:
        return {
            "M0": False,
            "M4_status": "M4_FALSE",
            "EXISTS_CLOSE": FALSE,
            "ALL_PATHS_CLOSE": FALSE,
            "B": None,
            "verification_status": "FAIL",
            "reason": "empty_config",
        }

    form_of = {o["occ_id"]: o["form"] for o in occurrences}
    left0 = frozenset(ids)

    def legal_next(remaining: frozenset[str], _seq: tuple[str, ...]) -> list[str]:
        return sorted(remaining)

    memo: dict = {}
    counters: dict = {}
    root = evaluate_state([], left0, form_of, closed_fn, legal_next, (), memo, max_states, counters)
    timed_out = counters.get("states", 0) > max_states
    status_m4 = m4_label(root.all_paths_close, timed_out)
    B = root.worst_first_close if status_m4 == "M4_TRUE" else None

    if status_m4 == "M4_TRUE":
        op = "SAT"
    elif status_m4 == "M4_FALSE":
        op = "COUNTEREXAMPLE_FOUND"
    elif status_m4 == "TIMEOUT":
        op = "TIMEOUT"
    else:
        op = "UNKNOWN"

    return {
        "M0": True,
        "EXISTS_CLOSE": root.exists_close,
        "ALL_PATHS_CLOSE": root.all_paths_close,
        "M4_status": status_m4,
        "M4": status_m4 == "M4_TRUE",
        "M3": status_m4 == "M4_TRUE",
        "B": B,
        "states": counters.get("states", 0),
        "verification_status": op,
        "note": "B finito solo se M4_TRUE; UNKNOWN non e' controesempio",
    }
