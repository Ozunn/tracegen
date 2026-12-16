"""Il costruttore tiene le ancore intere e non promuove lo sconosciuto."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from studio.services.oracle_24_census import (
    _BANK,
    _SEEDS,
    _canon,
    _rows,
)
from studio.services.oracle_porte_context import analyze

_WAVE = Path(__file__).resolve().parents[2] / "Esperimenti" / "oracolo_24" / "ondata_1_porta_A.jsonl"
_JUDGED = _WAVE.with_name("ondata_1_giudizio.json")


def anchor_book() -> list[dict[str, Any]]:
    """Ogni seme è un solo pensiero. I pezzi di semi diversi non si combinano."""
    admitted = []
    seen: set[str] = set()
    for row in _rows(_SEEDS):
        text = str(row.get("text") or "")
        key = _canon(text)
        if not key or key in seen:
            continue
        seen.add(key)
        admitted.append({
            "door": str(row.get("door") or ""),
            "text": text,
            "parts": [str(part) for part in row.get("fragments") or []],
            "scope": "ANCHOR_ONLY",
            "semantic_rule": "UNKNOWN",
            "editorial": "REVIEW_PENDING",
            "book_ready": False,
            "approved": False,
        })
    return admitted


def anchor_admits(text: str) -> bool:
    key = _canon(text)
    return any(_canon(item["text"]) == key for item in anchor_book())


def crosses_anchors(text: str) -> bool:
    """Vero se la frase incolla pezzi di semi diversi. Il seme intero non è un incrocio."""
    items = [item for item in anchor_book() if len(item["parts"]) == 3]
    target = _canon(text)
    if any(_canon(item["text"]) == target for item in items):
        return False
    for first in items:
        head = _canon(first["parts"][0])
        if not target.startswith(head + " "):
            continue
        rest = target[len(head) + 1:]
        for second in items:
            mid = _canon(second["parts"][1])
            if not rest.startswith(mid + " "):
                continue
            tail = rest[len(mid) + 1:]
            for third in items:
                if _canon(third["parts"][2]) != tail:
                    continue
                origins = {first["text"], second["text"], third["text"]}
                if len(origins) > 1:
                    return True
    return False


def split_seed(text: str) -> dict[str, Any]:
    """Un seme può mostrare i suoi tre pezzi, ma non li libera nel serbatoio."""
    if anchor_admits(text):
        item = next(row for row in anchor_book() if _canon(row["text"]) == _canon(text))
        return {
            "ok": True,
            "bound": True,
            "parts": item["parts"],
            "released_to_pool": 0,
            "approved": False,
        }
    if crosses_anchors(text):
        return {
            "ok": False,
            "bound": True,
            "parts": [],
            "released_to_pool": 0,
            "reason": "incrocio di semi diversi",
            "approved": False,
        }
    return {
        "ok": False,
        "bound": False,
        "parts": [],
        "released_to_pool": 0,
        "reason": "non è un seme",
        "approved": False,
    }


def seed_split_guard() -> dict[str, Any]:
    released = 0
    for item in anchor_book():
        released += int(split_seed(item["text"])["released_to_pool"])
    crossed = cross_example()["crossed"]
    blocked = split_seed(crossed)
    return {
        "seeds": len(anchor_book()),
        "parts_released": released,
        "cross_blocked": blocked["ok"] is False and blocked["released_to_pool"] == 0,
        "approved": False,
        "book_ready": False,
    }


def cross_example() -> dict[str, Any]:
    door_a = [item for item in anchor_book() if item["door"] == "A" and len(item["parts"]) == 3]
    mixed = f"{door_a[0]['parts'][0]} {door_a[1]['parts'][1]} {door_a[0]['parts'][2]}"
    return {
        "whole": door_a[0]["text"],
        "crossed": mixed,
        "crossed_rejected": crosses_anchors(mixed) and not anchor_admits(mixed),
        "whole_is_cross": crosses_anchors(door_a[0]["text"]),
        "approved": False,
        "book_ready": False,
    }


def judge_wave(path: Path | None = None) -> dict[str, Any]:
    source = path or _WAVE
    occupied = {_canon(str(row.get("text") or "")) for row in _rows(_BANK)}
    for row in _rows(_SEEDS):
        occupied.add(_canon(str(row.get("text") or "")))
        for part in row.get("fragments") or []:
            occupied.add(_canon(str(part)))
    seen: set[str] = set()
    items = []
    for row in _rows(source):
        text = str(row.get("text") or "")
        key = _canon(text)
        duplicate = key in occupied or key in seen
        seen.add(key)
        reading = str(analyze(text).get("function") or "unknown")
        role = int(row.get("role") or 0)
        expect = "nominal" if role in (0, 2) else "predicate"
        if duplicate:
            formal = "EXCLUDED_DUPLICATE"
        elif reading == expect:
            formal = "FORMAL_PASS"
        elif reading in {"unknown", "ambiguous", "broken"}:
            formal = "FORMAL_UNKNOWN"
        else:
            formal = "FORMAL_FAIL"
        items.append({
            "candidate_id": row.get("candidate_id"),
            "role": role,
            "text": text,
            "formal": formal,
            "reading": reading,
            "semantic_rule": "UNKNOWN",
            "editorial": "REVIEW_PENDING",
            "book_ready": False,
            "approved": False,
        })
    report = {
        "ok": len(items) == 36,
        "candidates": len(items),
        "formal_pass": sum(item["formal"] == "FORMAL_PASS" for item in items),
        "formal_unknown": sum(item["formal"] == "FORMAL_UNKNOWN" for item in items),
        "formal_fail": sum(item["formal"] == "FORMAL_FAIL" for item in items),
        "excluded_duplicate": sum(item["formal"] == "EXCLUDED_DUPLICATE" for item in items),
        "book_ready": 0,
        "semantic_rule": "UNKNOWN",
        "unknown_is_pass": False,
        "approved": False,
        "items": items,
    }
    _JUDGED.parent.mkdir(parents=True, exist_ok=True)
    _JUDGED.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report
