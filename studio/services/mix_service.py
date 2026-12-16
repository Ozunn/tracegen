"""P4 — composizione mix + snapshot sperimentale (CURRENT intatto)."""
from __future__ import annotations

from typing import Any, Callable

from studio.services import mix_engine
from studio.services.project_store import load_project, save_project, write_snapshot

CancelFn = Callable[[], bool]

# Overlay live: anteprima cursori senza scrivere project.json (~1MB).
_live_mix: dict[str, Any] | None = None

_MIX_INT_KEYS = (
    "n_pages",
    "density",
    "words_per_page",
    "max_occ",
    "verb_bias",
    "adv_bias",
    "adj_bias",
    "noun_bias",
    "family_balance",
)


def clear_live_mix() -> None:
    global _live_mix
    _live_mix = None


def effective_mix(proj: dict[str, Any] | None = None) -> dict[str, Any]:
    if _live_mix is not None:
        return dict(_live_mix)
    src = proj if proj is not None else load_project()
    return dict(src.get("mix") or {})


def _normalize_biases(mix: dict[str, Any]) -> None:
    keys = ["verb_bias", "adv_bias", "adj_bias", "noun_bias"]
    locks = mix.get("locks") or {}
    if any(locks.get(k) for k in keys):
        return
    s = sum(int(mix.get(k) or 0) for k in keys) or 1
    for k in keys:
        mix[k] = int(round(100 * int(mix.get(k) or 0) / s))


def _feas_for(proj: dict[str, Any], mix: dict[str, Any]) -> dict[str, Any]:
    from studio.services import kdp_layout as KDP

    feas = mix_engine.feasibility(list(proj.get("tokens") or []), mix)
    preset = str(mix.get("kdp_preset") or "kdp_a5")
    pages = int(mix.get("n_pages") or 8)
    kdp = KDP.estimate_budget(preset, pages)
    feas["kdp"] = kdp
    # densita' motore = forme/simbolo (1..8); distinta dall'obiettivo tipografico
    dens = int(mix.get("density") or 2)
    wpp = int(mix.get("words_per_page") or 0)
    max_occ = int(mix.get("max_occ") or 1)
    engine_need = dens * pages
    typo_need = (wpp * pages) if wpp > 0 else 0
    words_cap = int(kdp.get("words_book_est") or 0)
    forms_have = sum(int(v) for v in (feas.get("pools") or {}).values())
    feas["engine_forms_per_page"] = dens
    feas["words_per_page_target"] = wpp
    feas["max_occ"] = max_occ
    feas["print_words_need_proxy"] = engine_need
    feas["typo_words_need"] = typo_need
    feas["print_words_cap"] = words_cap
    feas["pool_forms_total"] = forms_have
    if typo_need > 0 and max_occ > 0:
        feas["typo_forms_min_cap"] = int((typo_need + max_occ - 1) // max_occ)
        feas["typo_feasible_pool"] = forms_have >= feas["typo_forms_min_cap"]
    if kdp.get("ok") and words_cap and typo_need > words_cap:
        feas["print_warn"] = (
            f"Obiettivo tipografico ({typo_need} occorrenze) oltre stima KDP ({words_cap})."
        )
    elif kdp.get("ok") and words_cap and engine_need > words_cap:
        feas["print_warn"] = (
            f"Proxy motore ({engine_need}) oltre stima parole KDP ({words_cap})."
        )
    return feas


def update_mix(*, persist: bool = True, **kwargs: Any) -> dict[str, Any]:
    """Aggiorna mix. persist=False = solo anteprima RAM (cursori fluidi)."""
    global _live_mix
    proj = load_project()
    mix = effective_mix(proj)
    for k, v in kwargs.items():
        if k == "kdp_preset":
            mix[k] = str(v)
        elif k in _MIX_INT_KEYS:
            mix[k] = int(v)
    _normalize_biases(mix)
    feas = _feas_for(proj, mix)
    if not persist:
        _live_mix = dict(mix)
        return {
            "ok": True,
            "mix": mix,
            "feasibility": feas,
            "persisted": False,
        }
    proj["mix"] = mix
    pipe = dict(proj.get("pipeline") or {})
    pipe["P4"] = "dirty"
    if proj.get("snapshot_id"):
        pipe["P5"] = "stale"
        pipe["P6"] = "stale"
    proj["pipeline"] = pipe
    save_project(proj)
    _live_mix = None
    return {
        "ok": True,
        "mix": mix,
        "feasibility": feas,
        "persisted": True,
    }


def preview_feasibility() -> dict[str, Any]:
    proj = load_project()
    return _feas_for(proj, effective_mix(proj))


def build_snapshot(
    seed: int = 35,
    *,
    cancel: CancelFn | None = None,
    commit: bool = True,
) -> dict[str, Any]:
    """Costruisce libro sperimentale rispettando n_pages/density/balance."""
    global _live_mix
    # commit overlay pending prima del build
    if _live_mix is not None:
        update_mix(persist=True)
    proj = load_project()
    mix = dict(proj.get("mix") or {})
    book = mix_engine.build_book(
        list(proj.get("tokens") or []),
        mix,
        seed=int(seed),
        cancel=cancel,
    )
    if cancel and cancel():
        return {"ok": False, "status": "CANCELLED", "cancelled": True, "committed": False}
    if not book.get("ok"):
        return {**book, "committed": False, "CURRENT_UNCHANGED": True}

    from studio.services import vocab_blacklist as VB

    bl_conflict = VB.conflict_in_pages(list(book.get("pages") or []))
    if bl_conflict.get("conflict"):
        return {
            "ok": False,
            "status": "BLOCKED",
            "reason": "blacklist_conflict",
            "message": bl_conflict.get("message"),
            "blacklist_conflict": bl_conflict,
            "committed": False,
            "CURRENT_UNCHANGED": True,
        }

    if not commit:
        return {
            **book,
            "committed": False,
            "CURRENT_UNCHANGED": True,
            "blacklist_conflict": bl_conflict,
        }

    if cancel and cancel():
        return {"ok": False, "status": "CANCELLED", "cancelled": True, "committed": False}

    snap = write_snapshot(
        {
            "kind": "editorial_mix",
            "seed": seed,
            "mix": mix,
            "lexica": book.get("lexica"),
            "pages": book.get("pages"),
            "pages_n": book.get("pages_n"),
            "checks": book.get("checks"),
            "book_valid": book.get("book_valid"),
            "status": book.get("status"),
            "feasibility": book.get("feasibility"),
            "blacklist_conflict": bl_conflict,
            "touches_current": False,
            "CERTIFIED": False,
        }
    )
    proj["snapshot_id"] = snap["snapshot_id"]
    proj["pipeline"]["P4"] = "ready"
    proj["pipeline"]["P5"] = "dirty"
    proj["pipeline"]["P6"] = "ready"
    save_project(proj)
    _live_mix = None
    return {
        "ok": True,
        "status": book.get("status"),
        "book_valid": book.get("book_valid"),
        "snapshot_id": snap["snapshot_id"],
        "pages_n": book.get("pages_n"),
        "checks": book.get("checks"),
        "feasibility": book.get("feasibility"),
        "blacklist_conflict": bl_conflict,
        "experimental": True,
        "committed": True,
        "CURRENT_UNCHANGED": True,
    }
