"""Selezione del dominio. Un solo successo non tiene il pezzo.

Per ogni terzetto che fallisce, almeno uno dei tre pezzi esce.
Poi si ricontrollano tutti gli incroci rimasti.
OR-Tools CP-SAT non e installato: stesso vincolo, scelta leggera.
L'assenza di una scheda non conta come errore.
"""
from __future__ import annotations

from collections import Counter
from typing import Any, Callable


def _worst(bad: list[tuple[dict, dict, dict]]) -> str:
    counts: Counter[str] = Counter()
    for square, triangle, circle in bad:
        for row in (square, triangle, circle):
            counts[str(row["id"])] += 1
    return sorted(counts, key=lambda ident: (-counts[ident], ident))[0]


def _counts(active: list[list[dict[str, Any]]], judge: Callable[..., dict[str, Any]], letter: str) -> dict[str, Any]:
    bad: list[tuple[dict, dict, dict]] = []
    unknown: list[tuple[dict, dict, dict]] = []
    passed_n = 0
    for square in active[0]:
        for triangle in active[1]:
            for circle in active[2]:
                state = judge(square["text"], triangle["text"], circle["text"], letter)["formal"]
                if state == "FORMAL_FAIL":
                    bad.append((square, triangle, circle))
                elif state == "FORMAL_UNKNOWN":
                    unknown.append((square, triangle, circle))
                elif state == "FORMAL_PASS":
                    passed_n += 1
    return {"bad": bad, "unknown": unknown, "passed": passed_n}


def _drop(active: list[list[dict[str, Any]]], ident: str) -> None:
    for bank in active:
        bank[:] = [row for row in bank if str(row["id"]) != ident]


def cover_failures(
    banks: list[list[dict[str, Any]]],
    judge: Callable[..., dict[str, Any]],
    letter: str,
) -> dict[str, Any]:
    active = [list(bank) for bank in banks]
    by_id = {str(row["id"]): row for bank in banks for row in bank}
    removed: list[dict[str, Any]] = []
    unverified: list[dict[str, Any]] = []
    for bucket, kind in ((removed, "bad"), (unverified, "unknown")):
        for _step in range(len(by_id) + 1):
            if any(not bank for bank in active):
                break
            seen = _counts(active, judge, letter)
            if not seen[kind]:
                break
            drop = _worst(seen[kind])
            _drop(active, drop)
            bucket.append(by_id[drop])
    seen = _counts(active, judge, letter) if all(active) else {"bad": [1], "unknown": [1], "passed": 0}
    return {
        "banks": active,
        "removed": removed,
        "unverified": unverified,
        "fail": len(seen["bad"]) if all(active) else 1,
        "unknown": len(seen["unknown"]) if all(active) else 1,
        "passed": seen["passed"] if all(active) else 0,
        "clean": all(active) and not seen["bad"] and not seen["unknown"],
        "universal": not removed and not unverified and all(active) and not seen["bad"] and not seen["unknown"],
    }
