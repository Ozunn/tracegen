"""Azioni laboratorio S01 (ricerca/espansione) senza toccare CURRENT."""
from __future__ import annotations

import json
from typing import Any

from app.adapters.paths import LAB, ensure_lab_on_path
from app.services.symbolic_experiment import current_book_hash, verify_experiment

OUT = LAB / "symbolic" / "out"
ORDER = ("square", "triangle", "rhombus", "circle")


def search_candidates(
    symbol: str | None = None,
    *,
    mode: str = "autonomous",
    strategy: str = "familiarity_proxy",
    cancel_flag: list | None = None,
) -> dict[str, Any]:
    ensure_lab_on_path()
    from symbolic.candidate_search import query_role_candidates, search_all_roles

    h0 = current_book_hash()
    if symbol:
        data = {
            symbol: query_role_candidates(
                symbol,
                mode=mode,  # type: ignore[arg-type]
                max_keep=30,
                strategy=strategy,  # type: ignore[arg-type]
                cancel_flag=cancel_flag,
            )
        }
        payload: dict[str, Any] = {
            "roles": data,
            "mode": mode,
            "strategy": strategy,
            "symbol": symbol,
        }
    else:
        payload = search_all_roles(
            mode=mode,  # type: ignore[arg-type]
            exclude_original=True,
            max_keep=30,
            strategy=strategy,  # type: ignore[arg-type]
            cancel_flag=cancel_flag,
        )
    payload["current_hash_before"] = h0
    payload["current_hash_after"] = current_book_hash()
    payload["current_unchanged"] = payload["current_hash_before"] == payload["current_hash_after"]
    OUT.mkdir(parents=True, exist_ok=True)
    name = "S01_CANDIDATES_AUTO.json" if mode == "autonomous" else "S01_CANDIDATES_GUIDED.json"
    (OUT / name).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "S01_CANDIDATES.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return payload


def run_micro_gate(cancel_flag: list | None = None) -> dict[str, Any]:
    ensure_lab_on_path()
    from symbolic.expansion_s01 import micro_gate_s01

    h0 = current_book_hash()
    report = micro_gate_s01(cancel_flag=cancel_flag)
    report["current_hash_before"] = h0
    report["current_hash_after"] = current_book_hash()
    report["current_unchanged"] = report["current_hash_before"] == report["current_hash_after"]
    return report


def verify_expanded_lexica(lexica: dict[str, list[str]], *, d: int, r_max: int) -> dict[str, Any]:
    return verify_experiment(lexica, d=d, r_max=r_max)


def combinatorial_growth(base_n: int, new_n: int, other_sizes: list[int]) -> dict[str, int]:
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


def load_corpus(name: str) -> list[dict]:
    from app.services.editorial_io import load_editorial

    if name == "S01":
        return load_editorial(OUT / "TRACES_S01_EDITORIAL.jsonl")
    return load_editorial(OUT / "TRACES_81_EDITORIAL.jsonl")
