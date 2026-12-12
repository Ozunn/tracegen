"""Mappa porte LMP: nucleo geometrico da LMP_DOORS_CORE (non inventa fatti)."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

_TRACE = Path(__file__).resolve().parents[2]
_DOORS_PATH = _TRACE / "Evergreen" / "LMP" / "LMP_DOORS_CORE.json"
_FIELDS_PATH = _TRACE / "Evergreen" / "LMP" / "LMP_FIELDS.json"

# Classi usabili come porte Mix (SI/NO/N/A su stato,lettura) quando note
_MIX_DOOR_CLASSES = frozenset(
    {
        "DOOR_HARD_OBSERVABLE",
        "DOOR_HARD_PARTIAL",
        "DOOR_HARD_APPLICABLE",
        "DOOR_HARD_WHEN_VALIDATED",
    }
)


@lru_cache(maxsize=1)
def _load_core() -> dict[str, Any]:
    if not _DOORS_PATH.is_file():
        return {
            "ok": False,
            "reason": "doors_core_missing",
            "path": str(_DOORS_PATH),
            "doors": [],
            "class_counts": {},
            "day1_mix_doors": [],
        }
    data = json.loads(_DOORS_PATH.read_text(encoding="utf-8"))
    data["ok"] = True
    data["path"] = str(_DOORS_PATH.relative_to(_TRACE)).replace("\\", "/")
    return data


def list_doors(
    door_class: str = "",
    area: str = "",
    mix_only: bool = False,
    query: str = "",
) -> dict[str, Any]:
    """Elenco porte consultabile (GUI Vocabolario tab Porte)."""
    core = _load_core()
    if not core.get("ok"):
        return core
    q = (query or "").strip().lower()
    dc = (door_class or "").strip()
    ar = (area or "").strip().lower()
    rows: list[dict[str, Any]] = []
    for d in core.get("doors") or []:
        fid = d.get("field_id") or ""
        klass = d.get("door_class") or ""
        if mix_only and klass not in _MIX_DOOR_CLASSES:
            continue
        if dc and klass != dc:
            continue
        if ar and not fid.startswith(ar + "."):
            continue
        if q:
            blob = " ".join(
                [
                    fid,
                    d.get("meaning_it") or "",
                    klass,
                    d.get("consumer_station") or "",
                ]
            ).lower()
            if q not in blob:
                continue
        rows.append(
            {
                "field_id": fid,
                "meaning_it": d.get("meaning_it"),
                "door_class": klass,
                "answer_kind": d.get("answer_kind"),
                "consumer_station": d.get("consumer_station"),
                "pipeline_use": d.get("pipeline_use"),
                "observe_path": d.get("observe_path"),
                "role_registry": d.get("role_registry"),
            }
        )
    return {
        "ok": True,
        "n": len(rows),
        "filter_n": len(rows),
        "total_doors": len(core.get("doors") or []),
        "class_counts": core.get("class_counts") or {},
        "day1_mix_n": len(core.get("day1_mix_doors") or []),
        "status": core.get("status"),
        "path": core.get("path"),
        "rows": rows,
        "note": (
            "Mappa domande-porte da LMP_FIELDS. "
            "Osservabile Morph ≠ VALIDATED. Soft ≠ esclusione."
        ),
    }


def door_summary() -> dict[str, Any]:
    core = _load_core()
    if not core.get("ok"):
        return core
    fields_n = 0
    if _FIELDS_PATH.is_file():
        fields_n = len(
            json.loads(_FIELDS_PATH.read_text(encoding="utf-8")).get("fields") or []
        )
    return {
        "ok": True,
        "status": core.get("status"),
        "path": core.get("path"),
        "fields_registry_n": fields_n,
        "doors_n": len(core.get("doors") or []),
        "class_counts": core.get("class_counts") or {},
        "day1_mix_doors": list(core.get("day1_mix_doors") or []),
        "day1_mix_n": len(core.get("day1_mix_doors") or []),
        "scientific_refs": core.get("scientific_refs") or [],
    }


def clear_cache() -> None:
    _load_core.cache_clear()
