"""Operazioni bridge aggiuntive (open folder, KDP, vocab paginato)."""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from studio.services import kdp_layout as KDP
from studio.services import vocab_blacklist as VB
from studio.services import vocab_service as VS
from studio.services.project_store import load_project, save_project


def vocab_page(
    role: str,
    query: str,
    limit: int = 80,
    offset: int = 0,
    bl_filter: str = "all",
    kind: str = "",
) -> dict[str, Any]:
    return VS.list_cards(
        role,
        query,
        limit=limit,
        offset=offset,
        bl_filter=bl_filter,
        kind=kind,
    )


def vocab_stats() -> dict[str, Any]:
    return VS.stats()


def open_path(path: str) -> dict[str, Any]:
    p = Path(path or "")
    if not p.exists():
        if p.parent.is_dir():
            target = p.parent
        else:
            return {"ok": False, "reason": "path_missing", "path": str(p)}
    else:
        target = p if p.is_dir() else p.parent
    try:
        os.startfile(str(target))  # noqa: S606 — Windows Esplora risorse
        return {"ok": True, "opened": str(target)}
    except OSError as exc:
        return {"ok": False, "reason": "open_failed", "error": str(exc)}


def kdp_presets() -> dict[str, Any]:
    return KDP.list_presets()


def kdp_budget(preset_id: str, n_pages: int) -> dict[str, Any]:
    return KDP.estimate_budget(preset_id or "kdp_6x9", int(n_pages or 8))


def set_kdp_preset(preset_id: str) -> dict[str, Any]:
    proj = load_project()
    mix = dict(proj.get("mix") or {})
    mix["kdp_preset"] = preset_id or "kdp_6x9"
    proj["mix"] = mix
    save_project(proj)
    budget = KDP.estimate_budget(mix["kdp_preset"], int(mix.get("n_pages") or 8))
    return {"ok": True, "mix": mix, "kdp": budget}


def set_vocab_action(form: str, action: str) -> dict[str, Any]:
    act = (action or "").lower()
    if act == "blacklist":
        return VS.set_list_membership(form, black=True)
    if act == "clear_black":
        return VS.set_list_membership(form, black=False)
    if act == "clear_all":
        return VS.clear_lists()
    if act == "seed_noise":
        return VB.seed_book_noise()
    if act.startswith("cat_on:"):
        return VB.apply_category(act.split(":", 1)[1], enable=True)
    if act.startswith("cat_off:"):
        return VB.apply_category(act.split(":", 1)[1], enable=False)
    # whitelist disabilitata
    if act in {"whitelist", "clear_white"}:
        return {"ok": False, "reason": "whitelist_disabled"}
    return {"ok": False, "reason": "action_unknown"}


def ensure_startup_seed() -> dict[str, Any]:
    from studio.services import source_catalog as SC

    return {
        "phrases": SC.ensure_seeded_if_empty(),
        "blacklist": VS.ensure_seeded_blacklist(),
    }


def list_sources() -> dict[str, Any]:
    from studio.services import source_catalog as SC

    return SC.list_sources()


def import_catalog_source(source_id: str) -> dict[str, Any]:
    from studio.services import source_catalog as SC

    return SC.import_source(source_id)


def import_all_validated() -> dict[str, Any]:
    from studio.services import source_catalog as SC

    return SC.import_all_validated()


def dumps(payload: dict[str, Any]) -> str:
    return json.dumps(payload, ensure_ascii=False)


def mix_update(
    n_pages: int,
    density: int,
    verb: int,
    adv: int,
    adj: int,
    noun: int,
    balance: int,
    *,
    persist: bool,
) -> dict[str, Any]:
    from studio.services import mix_service as MX

    return MX.update_mix(
        n_pages=n_pages,
        density=density,
        verb_bias=verb,
        adv_bias=adv,
        adj_bias=adj,
        noun_bias=noun,
        family_balance=balance,
        persist=persist,
    )
