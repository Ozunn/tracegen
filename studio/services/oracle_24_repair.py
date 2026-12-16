"""Conflitto fra verbi equivalenti della porta A. Non sceglie un vincitore."""
from __future__ import annotations

from typing import Any

from studio.services.oracle_24_frames import _closed_groups, judge_triple


def _class_signatures(groups: list[list[str]]) -> int:
    found: set[tuple[str, ...]] = set()
    for subject in groups[0]:
        for relation in groups[1]:
            for obj in groups[2]:
                judged = judge_triple(subject, relation, obj)
                if judged["state"] == "SEMANTIC_RULE_PASS":
                    found.add(tuple(judged["kinds"]))
    return len(found)


def _exact_singletons(names: list[str]) -> list[list[str]]:
    """Ogni coppia di verbi è un conflitto. Restano solo le scelte da un verbo."""
    found: list[list[str]] = []
    width = len(names)
    for mask in range(1, 1 << width):
        chosen = [names[index] for index in range(width) if mask >> index & 1]
        if len(chosen) == 1:
            found.append(chosen)
    return found


def _greedy_from_seed(names: list[str], seed: int) -> list[str]:
    """Toglie i verbi in conflitto, tenendo il seme di partenza."""
    kept = list(names)
    order = names[seed + 1:] + names[:seed]
    for name in order:
        if len(kept) > 1 and name in kept:
            kept.remove(name)
    return kept


def repair_door_a() -> dict[str, Any]:
    subjects, relations, objects = _closed_groups()
    exact = _exact_singletons(relations)
    greedy = [_greedy_from_seed(relations, index) for index in range(len(relations))]
    same = sorted(exact) == sorted(greedy)
    one = len(subjects) * len(objects)
    return {
        "relations": len(relations),
        "product_before": len(subjects) * len(relations) * len(objects),
        "class_signatures": _class_signatures([subjects, relations, objects]),
        "max_relations_kept": 1,
        "product_if_one_relation": one,
        "tied_choices": len(exact),
        "frozen": False,
        "winner": "",
        "methods_agree": same and len(exact) == len(relations),
        "alphabetical_tiebreak": False,
        "book_ready": False,
        "approved": False,
        "note": (
            f"{len(relations)} verbi sono equivalenti. "
            f"Tenerne uno lascerebbe {one} frasi della stessa famiglia. "
            "Nessuno è migliore: non si sceglie."
        ),
    }
