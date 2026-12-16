"""Fase 6 — scale crescenti densita' prodotto (oneste, no parole inventate).

Misura pool Spezza eleggibile e bound Mix; NON dichiara 100x300 se non dimostrato.
Usato da Qualita' (coda) e da prove CLI/GUI.
"""
from __future__ import annotations

from typing import Any

from studio.services.mix_diversity import necessary_bounds
from studio.services.mix_feasibility import FAMILIES, feasibility, pool_by_role
from studio.services.quality_coda_audit import (
    PRODUCT_DENSITY_TARGET,
    PRODUCT_PAGES_MIN,
    audit_product_density,
)
from studio.services.project_store import load_project
from studio.services.split_service import list_tokens


# Scale intermedie oneste (prove, non ridefinizione target).
# n_pages multiplo di 8 con bilanciamento 50 (2 famiglie x multipli di 4).
LADDER = (
    {"n_pages": 8, "density": 2, "label": "micro_8x2"},
    {"n_pages": 16, "density": 4, "label": "small_16x4"},
    {"n_pages": 32, "density": 8, "label": "mid_32x8"},
    {"n_pages": 64, "density": 16, "label": "mid_64x16"},
    {"n_pages": 96, "density": 60, "label": "hist_96x60"},
    {"n_pages": 104, "density": 120, "label": "stretch_104x120"},
    {"n_pages": 104, "density": PRODUCT_DENSITY_TARGET, "label": "target_104x300"},
)


def _mix_base(n_pages: int, density: int) -> dict[str, Any]:
    return {
        "n_pages": int(n_pages),
        "density": int(density),
        "verb_bias": 25,
        "adv_bias": 25,
        "adj_bias": 25,
        "noun_bias": 25,
        "family_balance": 50,
        "max_occ": 1,
    }


def ladder_probe(tokens: list[dict] | None = None) -> dict[str, Any]:
    """Prova fattibilita' Mix su scale crescenti senza inventare forme."""
    if tokens is not None:
        toks = list(tokens)
    else:
        toks = list(list_tokens() or [])
        if not toks:
            toks = list((load_project().get("tokens") or []))
    pools = pool_by_role(toks)
    pool_sizes = {k: len(v) for k, v in pools.items()}
    steps: list[dict[str, Any]] = []
    max_ok: dict[str, Any] | None = None
    first_block: dict[str, Any] | None = None
    from studio.services import mix_engine as ME

    for step in LADDER:
        mix = _mix_base(step["n_pages"], step["density"])
        feas = feasibility(toks, mix)
        feas_ok = bool(feas.get("ok"))
        build_ok = False
        build_reason = ""
        # Solo se feasibility verde: prova build (evita falsi verdi)
        if feas_ok:
            built = ME.build_book(toks, mix, seed=35)
            build_ok = bool(built.get("ok"))
            build_reason = str(built.get("reason") or built.get("status") or "")
        ok = bool(feas_ok and build_ok)
        row = {
            "label": step["label"],
            "n_pages": step["n_pages"],
            "density": step["density"],
            "ok": ok,
            "feas_ok": feas_ok,
            "build_ok": build_ok,
            "reason": ("" if ok else (build_reason or feas.get("reason") or "")),
            "message": feas.get("message") or "",
            "pools": dict(pool_sizes),
            "typo_vs_density": feas.get("typo_vs_density"),
            "density_soft_warn": feas.get("density_soft_warn"),
        }
        for fam in FAMILIES:
            for role in fam["roles"].values():
                n = pool_sizes.get(role) or 0
                bnd = necessary_bounds(
                    n, step["density"], max(1, step["n_pages"] // 4), max_occ=1
                )
                row[f"bound_{fam['key']}_{role}"] = {
                    "ok": bnd.get("ok"),
                    "need": bnd.get("need_forms_min_est"),
                    "N": n,
                }
        steps.append(row)
        if ok:
            max_ok = row
        elif first_block is None:
            first_block = row
    return {
        "ok": True,
        "pool_sizes": pool_sizes,
        "tokens_n": len(toks),
        "steps": steps,
        "max_feasible": max_ok,
        "first_blocked": first_block,
        "product_target": {
            "pages": PRODUCT_PAGES_MIN,
            "density": PRODUCT_DENSITY_TARGET,
            "demonstrated": bool(
                max_ok
                and max_ok.get("n_pages", 0) >= PRODUCT_PAGES_MIN
                and max_ok.get("density", 0) >= PRODUCT_DENSITY_TARGET
            ),
        },
        "claims_100x300": False,
        "note": (
            "Densita' = parametro Mix forme/simbolo; target prodotto ~300 forme "
            "distinte/pagina tipografica resta distinto. Nessuna parola inventata."
        ),
    }


def snapshot_vs_target(snap: dict[str, Any]) -> dict[str, Any]:
    dens = audit_product_density(snap)
    ladder = ladder_probe()
    return {
        "snapshot_density": dens,
        "ladder": {
            "max_feasible": ladder.get("max_feasible"),
            "first_blocked": ladder.get("first_blocked"),
            "product_target": ladder.get("product_target"),
            "pool_sizes": ladder.get("pool_sizes"),
        },
        "claims_100x300": False,
    }
