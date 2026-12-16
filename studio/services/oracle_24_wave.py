"""Ondata della porta B. Le copie e le promesse escono. Il resto non è il libro."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from studio.services.oracle_24_census import _BANK, _SEEDS, _canon, _rows
from studio.services.oracle_porte_context import analyze

_WAVE = Path(__file__).resolve().parents[2] / "Esperimenti" / "oracolo_24" / "ondata_2_porta_B.jsonl"
_FUNCTION = {
    "a", "al", "alla", "alle", "allo", "con", "da", "dai", "dal", "dalla",
    "del", "della", "delle", "dello", "di", "dopo", "durante", "e", "gli",
    "i", "il", "in", "la", "le", "lo", "nel", "nella", "non", "o", "per",
    "prima", "si", "un", "una", "uno",
}
_PROMISE = {"guarisce", "guariscono", "salva", "salvano", "risolve", "risolvono", "garantisce", "meritano"}


def _content(text: str) -> tuple[str, ...]:
    raw = _canon(text).replace(",", " ").replace(".", " ")
    return tuple(sorted(word for word in raw.split() if word not in _FUNCTION))


def judge_door_b(path: Path | None = None) -> dict[str, Any]:
    source = path or _WAVE
    occupied = {_canon(str(row.get("text") or "")) for row in _rows(_BANK)}
    seed_parts: list[str] = []
    for row in _rows(_SEEDS):
        occupied.add(_canon(str(row.get("text") or "")))
        for part in row.get("fragments") or []:
            text = str(part)
            occupied.add(_canon(text))
            if str(row.get("door") or "") == "B":
                seed_parts.append(text)
    seed_content = {_content(part) for part in seed_parts}
    seen: set[str] = set()
    items = []
    for row in _rows(source):
        text = str(row.get("text") or "")
        key = _canon(text)
        role = int(row.get("role") or 0)
        words = set(_canon(text).replace(",", " ").replace(".", " ").split())
        if key in occupied or key in seen:
            formal = "EXCLUDED_DUPLICATE"
        elif _content(text) in seed_content:
            formal = "NEAR_SEED"
        else:
            reading = str(analyze(text).get("function") or "unknown")
            if role == 0:
                formal = "FORMAL_UNKNOWN"
            elif role == 1 and reading == "nominal":
                formal = "FORMAL_PASS"
            elif role == 2 and reading == "predicate":
                formal = "FORMAL_PASS"
            elif reading in {"unknown", "ambiguous", "broken"}:
                formal = "FORMAL_UNKNOWN"
            else:
                formal = "FORMAL_FAIL"
        semantic = "SEMANTIC_RULE_FAIL" if words & _PROMISE else "SEMANTIC_RULE_UNKNOWN"
        seen.add(key)
        items.append({
            "candidate_id": row.get("candidate_id"),
            "role": role,
            "text": text,
            "formal": formal,
            "semantic_rule": semantic,
            "editorial": "REVIEW_PENDING",
            "book_ready": False,
            "approved": False,
        })
    kept = [item for item in items if item["formal"] not in {"EXCLUDED_DUPLICATE", "NEAR_SEED"} and item["semantic_rule"] != "SEMANTIC_RULE_FAIL"]
    copies = sum(item["formal"] in {"EXCLUDED_DUPLICATE", "NEAR_SEED"} for item in items)
    promises = sum(item["semantic_rule"] == "SEMANTIC_RULE_FAIL" for item in items)
    return {
        "door": "B",
        "candidates": len(items),
        "excluded_duplicate": sum(item["formal"] == "EXCLUDED_DUPLICATE" for item in items),
        "near_seed": sum(item["formal"] == "NEAR_SEED" for item in items),
        "copies": copies,
        "promise_fail": promises,
        "formal_unknown": sum(item["formal"] == "FORMAL_UNKNOWN" for item in items),
        "formal_pass": sum(item["formal"] == "FORMAL_PASS" for item in items),
        "still_unknown": sum(item["semantic_rule"] == "SEMANTIC_RULE_UNKNOWN" for item in kept),
        "book_ready": 0,
        "admitted": 0,
        "product_printed": 0,
        "unknown_is_pass": False,
        "approved": False,
        "items": items,
        "note": (
            f"Ondata B: {len(items)} candidati, {copies} copie, {promises} promessa. "
            f"Forma riconosciuta: {sum(item['formal'] == 'FORMAL_PASS' for item in items)}. "
            "Senso verificato: 0. Nel libro: 0."
        ),
    }
