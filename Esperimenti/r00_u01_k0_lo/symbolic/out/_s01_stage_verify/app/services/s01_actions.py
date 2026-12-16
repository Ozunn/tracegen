"""Azioni laboratorio S01 (ricerca/espansione) senza toccare CURRENT."""
from __future__ import annotations

import json
from typing import Any

from app.adapters.paths import LAB, ensure_lab_on_path
from app.services.symbolic_experiment import current_book_hash, verify_experiment

OUT = LAB / "symbolic" / "out"
ORDER = ("square", "triangle", "rhombus", "circle")


def search_candidates(symbol: str | None = None) -> dict[str, Any]:
    ensure_lab_on_path()
    from symbolic.candidate_search import query_role_candidates, search_all_roles

    h0 = current_book_hash()
    if symbol:
        data = {symbol: query_role_candidates(symbol, max_keep=30)}
        payload = {"roles": data, "mode": "one_symbol", "symbol": symbol}
    else:
        payload = search_all_roles(exclude_original=True, max_keep=30)
        payload["mode"] = "all_roles"
    payload["current_hash_before"] = h0
    payload["current_hash_after"] = current_book_hash()
    payload["current_unchanged"] = payload["current_hash_before"] == payload["current_hash_after"]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "S01_CANDIDATES.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return payload


def run_micro_gate() -> dict[str, Any]:
    ensure_lab_on_path()
    from symbolic.expansion_s01 import micro_gate_s01

    h0 = current_book_hash()
    report = micro_gate_s01()
    report["current_hash_before"] = h0
    report["current_hash_after"] = current_book_hash()
    report["current_unchanged"] = report["current_hash_before"] == report["current_hash_after"]
    return report


def verify_expanded_lexica(lexica: dict[str, list[str]], *, d: int, r_max: int) -> dict[str, Any]:
    return verify_experiment(lexica, d=d, r_max=r_max)


def combinatorial_growth(base_n: int, new_n: int, other_sizes: list[int]) -> dict[str, int]:
    """Contributo di una parola: da base_n a base_n+new_n sul ruolo."""
    prod_base = base_n
    for x in other_sizes:
        prod_base *= x
    prod_new = base_n + new_n
    for x in other_sizes:
        prod_new *= x
    return {
        "tuples_before": prod_base,
        "tuples_after": prod_new,
        "tuples_added": prod_new - prod_base,
    }
