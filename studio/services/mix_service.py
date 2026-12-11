"""P4 — composizione mix + snapshot sperimentale (CURRENT intatto)."""
from __future__ import annotations

from typing import Any, Callable

from studio.services import mix_engine
from studio.services.project_store import load_project, save_project, write_snapshot

CancelFn = Callable[[], bool]


def update_mix(**kwargs: Any) -> dict[str, Any]:
    proj = load_project()
    mix = dict(proj.get("mix") or {})
    for k, v in kwargs.items():
        if k == "kdp_preset":
            mix[k] = str(v)
        elif k in {
            "n_pages",
            "density",
            "verb_bias",
            "adv_bias",
            "adj_bias",
            "noun_bias",
            "family_balance",
        }:
            mix[k] = int(v)
    keys = ["verb_bias", "adv_bias", "adj_bias", "noun_bias"]
    locks = mix.get("locks") or {}
    if not any(locks.get(k) for k in keys):
        s = sum(int(mix.get(k) or 0) for k in keys) or 1
        for k in keys:
            mix[k] = int(round(100 * int(mix.get(k) or 0) / s))
    proj["mix"] = mix
    proj["pipeline"]["P4"] = "dirty"
    # invalidazione qualità/libro se mix cambia
    if proj.get("snapshot_id"):
        proj["pipeline"]["P5"] = "stale"
        proj["pipeline"]["P6"] = "stale"
    save_project(proj)
    return {"ok": True, "mix": mix, "feasibility": preview_feasibility()}


def preview_feasibility() -> dict[str, Any]:
    from studio.services import kdp_layout as KDP

    proj = load_project()
    mix = dict(proj.get("mix") or {})
    feas = mix_engine.feasibility(list(proj.get("tokens") or []), mix)
    preset = str(mix.get("kdp_preset") or "kdp_6x9")
    kdp = KDP.estimate_budget(preset, int(mix.get("n_pages") or 8))
    feas["kdp"] = kdp
    # coerenza tipografica: densita'*pagine vs budget parole (stima)
    dens = int(mix.get("density") or 2)
    pages = int(mix.get("n_pages") or 8)
    words_need = dens * pages  # forme/simbolo * pagine (proxy studio)
    words_cap = int(kdp.get("words_book_est") or 0)
    feas["print_words_need_proxy"] = words_need
    feas["print_words_cap"] = words_cap
    if kdp.get("ok") and words_cap and words_need > words_cap:
        feas["print_warn"] = (
            f"Proxy forme ({words_need}) oltre stima parole KDP ({words_cap})."
        )
    return feas


def build_snapshot(
    seed: int = 35,
    *,
    cancel: CancelFn | None = None,
    commit: bool = True,
) -> dict[str, Any]:
    """Costruisce libro sperimentale rispettando n_pages/density/balance."""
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
