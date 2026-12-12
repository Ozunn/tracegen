"""Rastrello: filtri da manifesto JSON; esegue solo checkbox + invarianti."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from studio.services import rastrello_prefs as RP
from studio.services import rastrello_tree as RT

_TRACE = Path(__file__).resolve().parents[2]
_FILTERS_PATH = _TRACE / "Evergreen" / "LMP" / "RASTRELLO_FILTERS.json"
POLICY_FALLBACK = "rastrello_oracolo_v2"
SCHEMA_VERSION = "2.5.1"


@lru_cache(maxsize=1)
def load_filter_registry() -> dict[str, Any]:
    if not _FILTERS_PATH.is_file():
        return {
            "ok": False,
            "reason": "filters_missing",
            "path": str(_FILTERS_PATH),
            "filters": [],
            "invariants": [],
            "policy_id": POLICY_FALLBACK,
        }
    data = json.loads(_FILTERS_PATH.read_text(encoding="utf-8"))
    data["ok"] = True
    data["path"] = str(_FILTERS_PATH.relative_to(_TRACE)).replace("\\", "/")
    return data


def clear_cache() -> None:
    load_filter_registry.cache_clear()


def get_saved_enabled() -> list[str]:
    return RP.get_enabled(load_filter_registry(), SCHEMA_VERSION)


def get_applied_ids() -> list[str]:
    return RP.get_applied_ids(load_filter_registry())


def save_rastrello_prefs(enabled_ids: list[str] | None) -> dict[str, Any]:
    return RP.save_enabled(load_filter_registry(), enabled_ids, SCHEMA_VERSION)


def list_filters_for_gui(
    query: str = "",
    letter: str = "",
) -> dict[str, Any]:
    reg = load_filter_registry()
    if not reg.get("ok"):
        return reg
    enabled = set(get_saved_enabled())
    applied = set(RP.get_applied_ids(reg))
    rows = [RT.filter_row(f, enabled) for f in (reg.get("filters") or [])]
    for r in rows:
        r["applied"] = r["filter_id"] in applied
        if r["applied"]:
            r["enabled"] = True
    vis = set(RT.visible_ids(rows, query=query, letter=letter))
    tree_rows = [r for r in rows if r["filter_id"] in vis] if (query or letter) else rows
    tree = RT.build_tree(tree_rows)
    flat = RT.flatten_tree(tree)
    for r in flat:
        if r.get("row_kind") == "leaf":
            r["applied"] = r.get("filter_id") in applied
            if r["applied"]:
                r["enabled"] = True
    from studio.services import rastrello_cascade as RC

    counters = RC.cascade_counters()
    return {
        "ok": True,
        "policy_id": reg.get("policy_id") or POLICY_FALLBACK,
        "schema_version": reg.get("schema_version") or SCHEMA_VERSION,
        "manifesto": reg.get("manifesto"),
        "path": reg.get("path"),
        "invariants": reg.get("invariants") or [],
        "manifesto_blurb": (
            "Albero del rastrello: cio' che e' black non si vede e non si usa. "
            "I filtri gia' eseguiti sul dizionario restano spuntati."
        ),
        "rows": rows,
        "tree": tree,
        "flat": flat,
        "letters": RT.letters_available(rows),
        "suggestions": RT.suggest(rows, query),
        "query": query,
        "letter": letter,
        "visible_ids": sorted(vis) if (query or letter) else [r["filter_id"] for r in rows],
        "enabled": sorted(enabled),
        "applied": RP.get_applied_ids(reg),
        "n_checkable": sum(1 for r in rows if r["checkable"]),
        "n_documented_only": sum(1 for r in rows if not r["checkable"]),
        "blacklist_n": counters.get("blacklist_n") or 0,
        "forms_distinct": counters.get("forms_distinct") or 0,
        "remaining_n": counters.get("remaining_n")
        if counters.get("remaining_n") is not None
        else max(
            0,
            int(counters.get("forms_distinct") or 0)
            - int(counters.get("blacklist_n") or 0),
        ),
        "phrases_hidden": counters.get("phrases_hidden") or 0,
        "aliases_suspended": counters.get("aliases_suspended") or 0,
    }


def _resolve_ids(enabled_ids: list[str] | None) -> tuple[dict[str, Any], list[str], dict[str, Any]]:
    reg = load_filter_registry()
    if not reg.get("ok"):
        return reg, [], {}
    by_id = {str(f.get("filter_id")): f for f in (reg.get("filters") or [])}
    if enabled_ids is None:
        ids = get_saved_enabled()
    else:
        ids = [str(x) for x in enabled_ids]
        save_rastrello_prefs(ids)
    return reg, ids, by_id


# API pubblica esecuzione/anteprima (modulo dedicato, limite 399)
from studio.services.rastrello_run import preview_rastrello, run_rastrello  # noqa: E402
