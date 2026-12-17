"""Tre modi di scegliere gli stessi pezzi. Il libro gia' stampato non si toglie."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_16"))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_17"))

from ortools.sat.python import cp_model
from scale16_measure import _good
from scale17_walk import KIND, canon
from studio.services.oracle_porte_verify import judge
from studio.services.page_fit import choice_fit, text_fit

ROLES = {
    "D": ("circumstance", "predicate", "object"), "T": ("circumstance", "subject", "predicate"),
    "N": ("subject", "predicate", "object"), "P": ("subject", "predicate", "object"),
    "NP_V_A_INF": ("subject", "predicate", "object"), "NP_VP_ADJ": ("subject", "predication", "adjunct"),
    "CIRC_IMP_ADJ": ("circumstance", "command", "adjunct"),
}


def _fit_cap(existing: list[str], rows: list[dict]) -> int:
    ranked = sorted(rows, key=lambda row: len(row["text"]), reverse=True)
    best = 0
    for count in range(1, len(ranked) + 1):
        bank = existing + [row["text"] for row in ranked[:count]]
        if text_fit(bank).get("ok") and choice_fit(len(bank)).get("ok"):
            best = count
        else:
            break
    return best


def _bad(kind: str, sense: str, texts: tuple[str, str, str]) -> bool:
    return not _good(judge(*texts, kind), sense, kind)


def conflicts(kind: str, sense: str, order: tuple[str, ...], banks: list[list[str]], groups: dict[str, list[dict]]) -> tuple[list, list, int]:
    pairs, triples, judged = [], [], 0
    for left, right in itertools.combinations(range(3), 2):
        third = 3 - left - right
        for one, two in itertools.product(groups[order[left]], groups[order[right]]):
            for old in banks[third]:
                texts = ["", "", ""]
                texts[left], texts[right], texts[third] = one["text"], two["text"], old
                judged += 1
                if _bad(kind, sense, (texts[0], texts[1], texts[2])):
                    pairs.append((one["id"], two["id"]))
                    break
    if all(groups[role] for role in order):
        for combo in itertools.product(*[groups[role] for role in order]):
            judged += 1
            if _bad(kind, sense, tuple(item["text"] for item in combo)):
                triples.append(tuple(item["id"] for item in combo))
    return pairs, triples, judged


def _score(chosen: list[dict], gaps: dict[str, int]) -> tuple[int, int]:
    credit, words = 0, 0
    by_role: dict[str, int] = {}
    for row in chosen:
        by_role[row["role"]] = by_role.get(row["role"], 0) + row["words"]
        words += row["words"]
    for role, added in by_role.items():
        credit += min(added, gaps[role]) * gaps[role]
    return credit, words


def _opens_triple(row: dict, chosen: list[dict], triples: set[tuple[str, str, str]]) -> bool:
    ids = {item["id"] for item in chosen}
    ids.add(row["id"])
    return any(set(triple).issubset(ids) for triple in triples)


def greedy(rows: list[dict], banned: set[tuple[str, str]], triples: set[tuple[str, str, str]], gaps: dict[str, int], caps: dict[str, int]) -> list[dict]:
    chosen, used = [], {role: 0 for role in caps}
    for row in sorted(rows, key=lambda item: (item["words"] * gaps[item["role"]], item["words"], item["id"]), reverse=True):
        if used[row["role"]] >= caps[row["role"]]:
            continue
        if any((min(row["id"], other), max(row["id"], other)) in banned for other in (item["id"] for item in chosen)):
            continue
        if _opens_triple(row, chosen, triples):
            continue
        chosen.append(row)
        used[row["role"]] += 1
    return chosen


def repair(rows: list[dict], chosen: list[dict], banned: set[tuple[str, str]], triples: set[tuple[str, str, str]], gaps: dict[str, int], caps: dict[str, int]) -> list[dict]:
    best = list(chosen)
    best_score = _score(best, gaps)
    for row in rows:
        if any(item["id"] == row["id"] for item in best):
            continue
        rivals = [item for item in best if (min(row["id"], item["id"]), max(row["id"], item["id"])) in banned]
        trial = [item for item in best if item not in rivals] + [row]
        counts: dict[str, int] = {}
        for item in trial:
            counts[item["role"]] = counts.get(item["role"], 0) + 1
        if any(counts[role] > caps[role] for role in counts):
            continue
        ids = {item["id"] for item in trial}
        if any(set(triple).issubset(ids) for triple in triples):
            continue
        if _score(trial, gaps) > best_score:
            best, best_score = trial, _score(trial, gaps)
    return best


def exact(rows: list[dict], pairs: list, triples: list, gaps: dict[str, int], caps: dict[str, int]) -> tuple[list[dict], str]:
    model = cp_model.CpModel()
    var = {row["id"]: model.NewBoolVar(row["id"]) for row in rows}
    for one, two in pairs:
        model.Add(var[one] + var[two] <= 1)
    for one, two, three in triples:
        model.Add(var[one] + var[two] + var[three] <= 2)
    by_role: dict[str, list] = {}
    for row in rows:
        by_role.setdefault(row["role"], []).append(row)
    credits = []
    for role, group in by_role.items():
        model.Add(sum(var[row["id"]] for row in group) <= caps[role])
        added = sum(var[row["id"]] * row["words"] for row in group)
        credit = model.NewIntVar(0, gaps[role], f"c_{role}")
        model.Add(credit <= added)
        credits.append(credit * gaps[role])
    model.Maximize(sum(credits) * 10000 + sum(var[row["id"]] * row["words"] for row in rows))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 15
    status = solver.Solve(model)
    chosen = [row for row in rows if solver.Value(var[row["id"]])] if status in {cp_model.OPTIMAL, cp_model.FEASIBLE} else []
    return chosen, solver.StatusName(status)
