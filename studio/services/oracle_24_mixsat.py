"""Confronto sul caso piccolo. Non è una prova sull'italiano."""
from __future__ import annotations

from functools import lru_cache
from typing import Any

SOLVER = "ortools 9.14.6206"
LICENSE = "Apache-2.0"


@lru_cache(maxsize=4)
def _movement(doors: int) -> dict[str, Any]:
    from ortools.sat.python import cp_model

    model = cp_model.CpModel()
    anchors = [(origin, slot) for origin in range(doors) for slot in range(2)]
    chosen: dict[tuple[tuple[int, int], int], Any] = {}
    for anchor in anchors:
        for door in range(doors):
            chosen[anchor, door] = model.new_bool_var(f"a{anchor[0]}_{anchor[1]}_d{door}")
        model.add(sum(chosen[anchor, door] for door in range(doors)) == 1)
    for door in range(doors):
        model.add(sum(chosen[anchor, door] for anchor in anchors) == 2)
        for origin in range(doors):
            model.add(sum(chosen[(origin, slot), door] for slot in range(2)) <= 1)
    moved = [
        chosen[(origin, slot), door]
        for origin, slot in anchors
        for door in range(doors)
        if door != origin
    ]
    model.maximize(sum(moved))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 2
    solver.parameters.num_search_workers = 1
    status = solver.status_name(solver.solve(model))
    value = int(solver.objective_value) if status in {"OPTIMAL", "FEASIBLE"} else None
    return {
        "doors": doors,
        "status": status,
        "optimal": status == "OPTIMAL",
        "moved": value,
        "anchors": doors * 2,
        "linguistic": False,
    }


def shared_piece() -> dict[str, Any]:
    """Due pensieri con lo stesso pezzo. Porte diverse sono impossibili."""
    from ortools.sat.python import cp_model

    def solve(apart: bool) -> str:
        model = cp_model.CpModel()
        chosen = {
            (thought, door): model.new_bool_var(f"t{thought}d{door}")
            for thought in (0, 1)
            for door in (0, 1)
        }
        for thought in (0, 1):
            model.add(sum(chosen[thought, door] for door in (0, 1)) == 1)
        model.add(chosen[0, 0] == chosen[1, 0])
        model.add(chosen[0, 1] == chosen[1, 1])
        if apart:
            model.add(chosen[0, 0] != chosen[1, 0])
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 2
        solver.parameters.num_search_workers = 1
        return solver.status_name(solver.solve(model))

    return {
        "apart": solve(True),
        "together": solve(False),
        "removed": 0,
        "linguistic": False,
    }


def compare_fixtures() -> dict[str, Any]:
    two = _movement(2)
    three = _movement(3)
    return {
        "solver": SOLVER,
        "license": LICENSE,
        "two_moved": two["moved"],
        "three_moved": three["moved"],
        "optimal": bool(two["optimal"] and three["optimal"]),
        "linguistic": False,
        "book_ready": False,
    }


@lru_cache(maxsize=2)
def assign_real(
    rows: tuple[tuple[str, str], ...],
    shared: tuple[str, str],
    letters: str,
    python_door: str,
) -> dict[str, Any]:
    """Assegna i pensieri veri. Il pezzo ripetuto resta nella stessa porta."""
    from ortools.sat.python import cp_model

    model = cp_model.CpModel()
    chosen: dict[tuple[str, int], Any] = {}
    door_count = len(letters)
    for thought_id, _origin in rows:
        for door_index in range(door_count):
            chosen[thought_id, door_index] = model.new_bool_var(f"t{len(chosen)}")
        model.add(sum(chosen[thought_id, door_index] for door_index in range(door_count)) == 1)
    for pair in shared:
        if len(pair) != 2:
            continue
        for door_index in range(door_count):
            model.add(chosen[pair[0], door_index] == chosen[pair[1], door_index])
    for door_index in range(door_count):
        occupied = sum(chosen[thought_id, door_index] for thought_id, _origin in rows)
        model.add(occupied <= 4)
        model.add(occupied >= 1)
    origin_index = {letter: index for index, letter in enumerate(letters)}
    moved_vars = []
    for thought_id, origin in rows:
        home = origin_index[origin]
        for door_index in range(door_count):
            if door_index != home:
                moved_vars.append(chosen[thought_id, door_index])
    model.maximize(sum(moved_vars))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 2
    solver.parameters.num_search_workers = 1
    status = solver.status_name(solver.solve(model))
    feasible = status in {"OPTIMAL", "FEASIBLE"}
    pair_door = ""
    together = False
    placed: list[tuple[str, str]] = []
    if feasible:
        for thought_id, _origin in rows:
            for door_index, letter in enumerate(letters):
                if solver.value(chosen[thought_id, door_index]):
                    placed.append((thought_id, letter))
                    break
        if shared and isinstance(shared[0], tuple):
            pair_door = dict(placed).get(shared[0][0], "")
        together = bool(pair_door) and all(
            dict(placed).get(pair[0]) == dict(placed).get(pair[1]) for pair in shared if len(pair) == 2
        )
    return {
        "status": status,
        "optimal": status == "OPTIMAL",
        "moved": int(solver.objective_value) if feasible else None,
        "removed": 0 if feasible else None,
        "together": together if feasible else False,
        "pair_door": pair_door,
        "placement": tuple(placed),
        "same_door": bool(pair_door) and pair_door == python_door,
        "linguistic": False,
    }
