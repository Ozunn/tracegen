"""Un terzetto vietato può avere tutte le coppie buone. Non è l'italiano."""
from __future__ import annotations

import importlib.util
from itertools import product
from typing import Any

from studio.services.oracle_24_render import PACKAGE


def _demo():
    path = PACKAGE / "tools" / "selection_demo.py"
    spec = importlib.util.spec_from_file_location("selection_demo_triple", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def repair_forbidden_triple() -> dict[str, Any]:
    module = _demo()
    domains = [["A0", "A1"], ["B0", "B1"], ["C0", "C1"]]
    meta = {name: {"concept": name, "quality": 1} for group in domains for name in group}
    verdict = {triple: "PASS" for triple in product(*domains)}
    banned = ("A0", "B0", "C0")
    verdict[banned] = "FAIL"
    good = [triple for triple, state in verdict.items() if state == "PASS"]
    pairs_complete = all(
        len({tuple(triple[axis] for axis in axes) for triple in good}) == 4
        for axes in ((0, 1), (0, 2), (1, 2))
    )
    found = module.exact_small(domains, verdict, meta)
    optimal = [list(group) for group in found[1]]
    greedy = [list(group) for group in module.greedy(domains, verdict, meta)]
    pieces = [name for group in domains for name in group]
    removed_exact = sorted(set(pieces) - {name for group in optimal for name in group})
    removed_greedy = sorted(set(pieces) - {name for group in greedy for name in group})
    return {
        "linguistic": False,
        "pairs_complete": pairs_complete,
        "good_triples": len(good),
        "legacy_kept": 6,
        "legacy_closed": module.closed(domains, verdict),
        "exact_closed": module.closed(optimal, verdict),
        "greedy_closed": module.closed(greedy, verdict),
        "removed_exact": removed_exact,
        "removed_greedy": removed_greedy,
        "same_piece": removed_exact == removed_greedy,
        "banned_still_reachable": banned in set(product(*optimal)),
        "adopted": False,
        "book_ready": False,
        "approved": False,
        "note": (
            "Prova di logica, non è l'italiano. Le coppie del caso vietato "
            "ci sono tutte. Tenerle lascia la frase vietata. I due metodi "
            "tolgono un pezzo diverso: non si adotta nessuno dei due."
        ),
    }
