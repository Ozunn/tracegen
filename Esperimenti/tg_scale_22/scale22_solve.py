"""Sceglie un solo posto per ogni pezzo. Non pubblica e non tocca T e Z."""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "Esperimenti" / "tg_scale_17"))

from ortools.sat.python import cp_model
from scale17_solve import ROLES, _fit_cap, conflicts
from scale22_common import KIND, POOR_COLUMNS, load_families
from studio.services.oracle_porte_verify import judge
from studio.services.page_fit import choice_fit, text_fit
from studio.services.scale_measures import _tokens

ADVICE = {"A", "H", "P", "V", "W"}


def _bases(families: list[dict]) -> dict[tuple[str, str], tuple[list[str], int]]:
    found = {}
    for door in families:
        order = ROLES[KIND[door["letter"]]]
        for index, role in enumerate(order):
            bank = [text for text in door["banks"][index] if text]
            words = len([tok for text in bank for tok in _tokens(text)])
            found[(door["letter"], role)] = (bank, words)
    return found


def _rank(row: dict, bases: dict) -> tuple:
    column = (row["door"], row["role"])
    base = bases[column][1]
    poor = 0 if column in POOR_COLUMNS else (1 if base < 150 else 2)
    brevity = row["words"] if row["door"] in ADVICE else -row["words"]
    return (poor, base, brevity, row["id"])


def _greedy(rows: list[dict], banned: set[tuple[str, str]], triples: set[tuple[str, ...]], caps: dict, bases: dict) -> list[dict]:
    chosen, used, counts, words_added = [], set(), Counter(), Counter()
    for row in sorted(rows, key=lambda item: _rank(item, bases)):
        column = (row["door"], row["role"])
        if row["canonical"] in used or counts[column] >= caps[column]:
            continue
        if words_added[column] >= max(0, 300 - bases[column][1]):
            continue
        if any((min(row["id"], other["id"]), max(row["id"], other["id"])) in banned for other in chosen):
            continue
        ids = {item["id"] for item in chosen} | {row["id"]}
        if any(set(triple).issubset(ids) for triple in triples):
            continue
        chosen.append(row)
        used.add(row["canonical"])
        counts[column] += 1
        words_added[column] += row["words"]
    return chosen


def _repair(rows: list[dict], chosen: list[dict], banned: set[tuple[str, str]], triples: set[tuple[str, ...]], caps: dict, bases: dict) -> list[dict]:
    best = list(chosen)

    def score(group: list[dict]) -> tuple:
        added = Counter()
        for row in group:
            added[(row["door"], row["role"])] += row["words"]
        minimum = min(bases[column][1] + added[column] for column in POOR_COLUMNS)
        under = sum(added[column] for column in added if bases[column][1] < 150)
        return (minimum, under, len(group))

    best_score = score(best)
    for row in rows:
        if any(item["id"] == row["id"] for item in best):
            continue
        rivals = [item for item in best if item["canonical"] == row["canonical"] or (min(row["id"], item["id"]), max(row["id"], item["id"])) in banned]
        trial = [item for item in best if item not in rivals] + [row]
        counts = Counter((item["door"], item["role"]) for item in trial)
        if any(counts[column] > caps[column] for column in counts):
            continue
        ids = {item["id"] for item in trial}
        if any(set(triple).issubset(ids) for triple in triples):
            continue
        if score(trial) > best_score:
            best, best_score = trial, score(trial)
    return best


def _exact(rows: list[dict], pairs: list[tuple[str, str]], triples: list[tuple[str, ...]], caps: dict, bases: dict) -> tuple[list[dict], str]:
    """Il minimo delle colonne corte pesa piu' di ogni parola. Oltre il buco verso 300 una tessera non dà punteggio."""
    if not rows:
        return [], "EMPTY"
    model = cp_model.CpModel()
    var = {row["id"]: model.NewBoolVar(str(row["id"])) for row in rows}
    for one, two in pairs:
        if one in var and two in var:
            model.Add(var[one] + var[two] <= 1)
    for triple in triples:
        present = [var[item] for item in triple if item in var]
        if len(present) == len(triple):
            model.Add(sum(present) <= len(triple) - 1)
    for group in _buckets(rows, "canonical").values():
        model.Add(sum(var[row["id"]] for row in group) <= 1)
    added = {}
    credits = []
    for column, group in _buckets(rows, None).items():
        model.Add(sum(var[row["id"]] for row in group) <= caps.get(column, 0))
        added[column] = sum(var[row["id"]] * int(row["words"]) for row in group)
        gap = max(0, 300 - bases[column][1])
        credit = model.NewIntVar(0, gap, f"c_{column[0]}_{column[1]}")
        model.Add(credit <= added[column])
        credits.append(credit * max(gap, 1))
    floor = model.NewIntVar(0, 400, "minimo")
    for column in POOR_COLUMNS:
        model.Add(floor <= bases[column][1] + added.get(column, 0))
    model.Maximize(floor * 1000000 + sum(credits) - sum(var.values()))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 30
    status = solver.Solve(model)
    if status not in {cp_model.OPTIMAL, cp_model.FEASIBLE}:
        return [], solver.StatusName(status)
    return [row for row in rows if solver.Value(var[row["id"]])], solver.StatusName(status)


def _buckets(rows: list[dict], field: str | None) -> dict:
    found: dict = defaultdict(list)
    for row in rows:
        key = row[field] if field else (row["door"], row["role"])
        found[key].append(row)
    return found


def _fits(chosen: list[dict], bases: dict) -> list[dict]:
    kept = list(chosen)
    while True:
        overflow = []
        grouped: dict[tuple[str, str], list[dict]] = defaultdict(list)
        for row in kept:
            grouped[(row["door"], row["role"])].append(row)
        for column, group in grouped.items():
            bank = bases[column][0] + [row["text"] for row in group]
            if not (text_fit(bank).get("ok") and choice_fit(len(bank)).get("ok")):
                overflow.append(max(group, key=lambda row: row["words"]))
        if not overflow:
            return kept
        drop = {item["id"] for item in overflow}
        kept = [row for row in kept if row["id"] not in drop]


def main() -> int:
    eligible = json.loads((HERE / "evidence" / "ELIGIBLE.json").read_text(encoding="utf-8"))
    if not eligible:
        note = {"method": "vuoto", "status": "EMPTY", "selected": 0, "words": 0, "eligible_positions": 0, "frozen": ["T", "Z"]}
        (HERE / "evidence" / "SOLVER_NOTE.json").write_text(json.dumps(note, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (HERE / "evidence" / "SELECTED.json").write_text("[]\n", encoding="utf-8")
        print(json.dumps(note, ensure_ascii=False))
        return 0
    families = load_families(ROOT / "Esperimenti/tg_scale_21/job/families.json")
    bases = _bases(families)
    banks_of = {door["letter"]: [[text for text in bank if text] for bank in door["banks"]] for door in families}
    sense = {letter: judge(banks[0][0], banks[1][0], banks[2][0], KIND[letter]).get("sense_id") for letter, banks in banks_of.items()}
    caps = {}
    for column, (bank, _base_words) in bases.items():
        group = [row for row in eligible if (row["door"], row["role"]) == column]
        caps[column] = _fit_cap(bank, group) if group else 0
        print("cap", column[0], column[1], caps[column], flush=True)
    banned: set[tuple[str, str]] = set()
    triple_set: set[tuple[str, ...]] = set()
    first = _greedy(eligible, banned, triple_set, caps, bases)
    second = _repair(eligible, list(first), banned, triple_set, caps, bases)
    third, status = _exact(eligible, [], [], caps, bases)
    chosen = _fits(third or second or first, bases)
    judged = dropped = 0
    for _cycle in range(8):
        found_pairs, found_triples = [], []
        for letter, banks in banks_of.items():
            if letter in {"T", "Z"}:
                continue
            rows = [row for row in chosen if row["door"] == letter]
            if len({row["role"] for row in rows}) < 2:
                continue
            order = ROLES[KIND[letter]]
            groups = {role: [row for row in rows if row["role"] == role] for role in order}
            pairs, triples, seen = conflicts(KIND[letter], sense[letter] or "", order, banks, groups)
            found_pairs.extend(pairs)
            found_triples.extend(triples)
            judged += seen
            print("testimoni", letter, len(pairs), len(triples), flush=True)
        if not found_pairs and not found_triples:
            break
        lose = set()
        for one, two in found_pairs:
            lose.add(two)
        for triple in found_triples:
            lose.add(triple[-1])
        chosen = [row for row in chosen if row["id"] not in lose]
        dropped += len(lose)
    sets = [{row["id"] for row in group} for group in (first, second, _fits(third, bases) if third else [])]
    note = {
        "method": "cp-sat-poi-testimoni" if status == "OPTIMAL" else status,
        "status": status, "same_set_before_witnesses": sets[0] == sets[1] == sets[2],
        "sizes_before_witnesses": [len(group) for group in (first, second, third)],
        "eligible_positions": len(eligible), "eligible_surfaces": len({row["canonical"] for row in eligible}),
        "witness_pairs_dropped": dropped, "witness_judged": judged,
        "selected": len(chosen), "words": sum(row["words"] for row in chosen),
        "surfaces": len({row["canonical"] for row in chosen}),
        "objective": "Si alza prima il minimo delle sette colonne corte. Poi contano solo le parole che chiudono il buco verso 300. Una tessera in piu', a buco gia' chiuso, non entra. I conflitti fra tessere nuove si tolgono dopo, con un controesempio, non con tutte le coppie del pool.",
        "frozen": ["T", "Z"],
        "sources": dict(Counter(row["source"] for row in chosen)),
        "poor_kept": {f"{door}:{role}": sum(1 for row in chosen if row["door"] == door and row["role"] == role) for door, role in POOR_COLUMNS},
        "adjuncts_kept": sum(1 for row in chosen if row["role"] == "adjunct"),
        "adjuncts_flagged": sum(1 for row in chosen if row.get("dubbio")),
    }
    (HERE / "evidence" / "SOLVER_NOTE.json").write_text(json.dumps(note, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (HERE / "evidence" / "SELECTED.json").write_text(json.dumps(chosen, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"selected": note["selected"], "words": note["words"], "status": status}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
