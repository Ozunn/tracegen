"""Ricerca di domini compatibili. Il risultato e' il migliore trovato, non un ottimo dimostrato."""
from __future__ import annotations

import itertools
from typing import Any

from studio.services.oracle_porte_verify import _flex, _government, _morph, _tokens, _verb, judge
from studio.services.porte_constituent import closed_complement, closed_predicate, closed_subject
from studio.services.porte_argument_shape import _PREPS, shape, unwrap
from studio.services.porte_verb_reading import subject_number
from studio.services.scale_domain import judge_triple


def _kind(end: str) -> tuple:
    seen = unwrap(_tokens(end))
    prep = ""
    body = seen
    if len(seen) > 1 and seen[0] in _PREPS:
        prep = seen[0]
        body = seen[1:]
    return (prep or "-", shape(body, _morph, _flex))


def _parts(thought: dict[str, Any]) -> list[str] | None:
    parts = thought.get("fragments") or thought.get("parts")
    if not isinstance(parts, list) or len(parts) != 3:
        return None
    if " ".join(str(part) for part in parts) != str(thought.get("text") or ""):
        return None
    return [str(part) for part in parts]


def grow_verified(thoughts: list[dict[str, Any]], width: int, repairs: int = 6, max_paths: int = 8000) -> dict[str, Any]:
    """Costruisce un prodotto senza FAIL formali. Gli UNKNOWN non entrano nel dominio verificato."""
    from studio.services.oracle_porte_verify import (
        _ART_PL, _ART_SG, _SKIP, _feat, _morph, _phrase_number, _tokens,
    )
    middles: dict[str, dict[str, Any]] = {}
    starts: dict[str, str] = {}
    for thought in thoughts:
        parts = _parts(thought)
        if parts is None:
            continue
        start, middle, end = parts
        if not closed_subject(_tokens(start), _morph, _flex):
            continue
        if not closed_predicate(_tokens(middle), _morph):
            continue
        if not closed_complement(_tokens(end), _morph, _flex):
            continue
        if start not in starts:
            starts[start] = subject_number(start, _tokens, _morph, _feat, _phrase_number, _ART_SG, _ART_PL, _SKIP)
        verb = _verb(middle, "Fin")
        if verb is None or not verb.get("lemma") or not verb.get("number"):
            continue
        slot = middles.setdefault(middle, {"lemma": verb["lemma"], "number": verb["number"], "surface": verb["token"]})
        slot.setdefault("ends", set()).add(end)
    ends = sorted({end for slot in middles.values() for end in slot["ends"]})
    kinds = {end: _kind(end) for end in ends}
    gov: dict[tuple[str, tuple], str] = {}
    sample: dict[tuple, str] = {}
    for end, kind in kinds.items():
        sample.setdefault(kind, end)
    for slot in middles.values():
        for kind, end in sample.items():
            key = (slot["lemma"], kind)
            if key not in gov:
                gov[key] = str(_government(slot["lemma"], end, slot["surface"]).get("state"))
    best: dict[str, Any] | None = None
    numbers = sorted({slot["number"] for slot in middles.values()})
    for number in numbers:
        pool = [middle for middle, slot in middles.items() if slot["number"] == number]
        pool.sort(key=lambda mid: sum(gov[(middles[mid]["lemma"], kinds[end])] == "PASS" for end in ends), reverse=True)
        chosen: list[str] = []
        shared: set[str] | None = None
        for middle in pool:
            slot = middles[middle]
            passed = {end for end in ends if gov[(slot["lemma"], kinds[end])] == "PASS"}
            trial = passed if shared is None else shared & passed
            if len(trial) < 1:
                continue
            if shared is not None and len(chosen) >= width and len(trial) < min(width, len(shared)):
                continue
            chosen.append(middle)
            shared = trial
            if len(chosen) >= width:
                break
        if not chosen or not shared:
            continue
        start_bank = [text for text, num in starts.items() if num == number][:width]
        middle_bank = chosen[:width]
        end_bank = sorted(shared)[:width]
        if not start_bank or not end_bank:
            continue
        while start_bank and middle_bank and end_bank and len(start_bank) * len(middle_bank) * len(end_bank) > max_paths:
            longest = max((start_bank, middle_bank, end_bank), key=len)
            longest.pop()
        verified = _verify(start_bank, middle_bank, end_bank, repairs)
        if verified.get("verified"):
            if best is None or verified["paths"] > best["paths"]:
                best = verified
    return best or {"paths": 0, "formal": {"FORMAL_PASS": 0, "FORMAL_FAIL": 0, "FORMAL_UNKNOWN": 0}, "banks": [[], [], []], "admitted": 0}


def _verify(starts: list[str], middles: list[str], ends: list[str], repairs: int) -> dict[str, Any]:
    banks = [
        [part for part in starts if closed_subject(_tokens(part), _morph, _flex)],
        [part for part in middles if closed_predicate(_tokens(part), _morph)],
        [part for part in ends if closed_complement(_tokens(part), _morph, _flex)],
    ]
    if any(not bank for bank in banks):
        return {"banks": banks, "formal": {"FORMAL_PASS": 0, "FORMAL_FAIL": 0, "FORMAL_UNKNOWN": 0}, "paths": 0, "admitted": 0, "verified": False, "judged": 0}
    cache: dict[tuple[str, str, str], tuple[str, str]] = {}

    def verdict_of(triple: tuple[str, str, str]) -> tuple[str, str]:
        if triple not in cache:
            row = judge(*triple, "N")
            cache[triple] = (row["formal"], row["semantic"])
        return cache[triple]

    def acceptable(triple: tuple[str, str, str]) -> bool:
        formal, semantic = verdict_of(triple)
        return formal == "FORMAL_PASS" and semantic != "SEMANTIC_FAIL"

    for _ in range(repairs + 1):
        formal = {"FORMAL_PASS": 0, "FORMAL_FAIL": 0, "FORMAL_UNKNOWN": 0}
        semantic_fail = 0
        blame: dict[str, int] = {}
        for triple in itertools.product(*banks):
            kind, semantic = verdict_of(triple)
            formal[kind] = formal.get(kind, 0) + 1
            if semantic == "SEMANTIC_FAIL":
                semantic_fail += 1
            if not acceptable(triple):
                for part in triple:
                    blame[part] = blame.get(part, 0) + 1
        if formal["FORMAL_FAIL"] == 0 and formal["FORMAL_UNKNOWN"] == 0 and semantic_fail == 0:
            return {"banks": banks, "formal": formal, "semantic_fail": 0, "paths": formal["FORMAL_PASS"], "admitted": 0, "author": "ASSENTE", "gpt": "ASSENTE", "verified": True, "judged": len(cache)}
        if not blame:
            break
        worst = max(blame, key=blame.get)
        banks = [[part for part in bank if part != worst] for bank in banks]
        if any(not bank for bank in banks):
            break
    formal = {"FORMAL_PASS": 0, "FORMAL_FAIL": 0, "FORMAL_UNKNOWN": 0}
    for triple in itertools.product(*banks):
        formal[verdict_of(triple)[0]] += 1
    return {"banks": banks, "formal": formal, "paths": sum(formal.values()), "admitted": 0, "verified": False, "judged": len(cache)}


def compare_small(thoughts: list[dict[str, Any]], limit: int = 6) -> dict[str, Any]:
    """Tre metodi sullo stesso piccolo insieme. L'ottimo vale solo dentro questo insieme."""
    rows = []
    for thought in thoughts:
        parts = _parts(thought)
        if parts is not None:
            rows.append(parts)
        if len(rows) >= limit:
            break
    starts = list(dict.fromkeys(part[0] for part in rows))
    middles = list(dict.fromkeys(part[1] for part in rows))
    ends = list(dict.fromkeys(part[2] for part in rows))
    judged = {(a, b, c): judge(a, b, c, "N")["formal"] for a, b, c in itertools.product(starts, middles, ends)}
    exhaustive = _best_cube(starts, middles, ends, judged)
    greedy = grow_verified([
        {"text": " ".join(part), "parts": part} for part in rows
    ], width=min(3, len(starts), len(middles), len(ends)))
    solved = _cpsat(starts, middles, ends, judged)
    return {
        "pool": {"starts": len(starts), "middles": len(middles), "ends": len(ends), "triples": len(judged)},
        "exhaustive_best_pass": exhaustive,
        "greedy_paths": greedy.get("paths", 0),
        "cpsat": solved,
        "optimum_is_local": True,
    }


def _best_cube(starts, middles, ends, judged) -> int:
    best = 0
    for chosen_s in itertools.combinations(starts, min(3, len(starts))):
        for chosen_m in itertools.combinations(middles, min(3, len(middles))):
            for chosen_e in itertools.combinations(ends, min(3, len(ends))):
                formal = [judged[(a, b, c)] for a, b, c in itertools.product(chosen_s, chosen_m, chosen_e)]
                if "FORMAL_FAIL" in formal or "FORMAL_UNKNOWN" in formal:
                    continue
                best = max(best, len(formal))
    return best


def _cpsat(starts, middles, ends, judged) -> dict[str, Any]:
    from ortools.sat.python import cp_model
    model = cp_model.CpModel()
    use_s = [model.new_bool_var(f"s{i}") for i in range(len(starts))]
    use_m = [model.new_bool_var(f"m{i}") for i in range(len(middles))]
    use_e = [model.new_bool_var(f"e{i}") for i in range(len(ends))]
    model.add(sum(use_s) <= 3)
    model.add(sum(use_m) <= 3)
    model.add(sum(use_e) <= 3)
    for i, a in enumerate(starts):
        for j, b in enumerate(middles):
            for k, c in enumerate(ends):
                if judged[(a, b, c)] != "FORMAL_PASS":
                    model.add(use_s[i] + use_m[j] + use_e[k] <= 2)
    model.maximize(sum(use_s) + sum(use_m) + sum(use_e))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 2
    solver.parameters.num_search_workers = 1
    status = solver.status_name(solver.solve(model))
    return {"status": status, "objective": int(solver.objective_value) if status in {"OPTIMAL", "FEASIBLE"} else None}


def old_search_is_narrow(thoughts: list[dict[str, Any]]) -> dict[str, Any]:
    """Dimostra i limiti di search_cube senza sostituirlo nel pannello storico."""
    from studio.services.scale_domain import search_cube
    found = search_cube(thoughts, budget=8)
    return {
        "uses_origin_pairs": True,
        "uses_first_three_per_family": True,
        "ranks_by_pass_without_requiring_zero_fail": True,
        "sample_pass": None if found is None else found["formal_pass"],
        "sample_fail": None if found is None else found["formal"].get("FORMAL_FAIL"),
        "judge_used": judge_triple("Il coraggio", "dipende", "la volontà.")["formal"],
    }
