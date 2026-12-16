"""Allocatore Mix costruttivo bilanciato (036 REV.A) — rispetta max_occ globale.

Algoritmo primario: finestre scorrevoli su gruppi (fixture GPT 100x60).
Fallback: greedy per forme meno usate sotto il cap.
Non materializza C(N,d). Verificatore indipendente in layout_verifier.
"""
from __future__ import annotations

import math
from collections import Counter
from typing import Any

from studio.services.mix_diversity import necessary_bounds, page_multiset


def _norm(forms: list[str]) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for f in forms:
        s = str(f or "").strip().casefold()
        if not s or s in seen:
            continue
        seen.add(s)
        out.append(s)
    return out


def sliding_window_pages(
    forms: list[str],
    *,
    n_pages: int,
    density: int,
    max_occ: int,
) -> dict[str, Any]:
    """Costruzione tipo fixture GPT: gruppi da (density/max_occ) se divisibile.

    Per densita' D, pagine P, cap R con D % R == 0 e N == P * (D // R) * R / R
    cioe' N == P * (D // R) quando ogni elemento compare esattamente R volte:
    N * R == P * D  =>  N == P * D / R.
    """
    uniq = _norm(forms)
    n, p, d, r = len(uniq), int(n_pages), int(density), int(max_occ)
    bnd = necessary_bounds(n, d, p, r)
    if not bnd["ok"]:
        return {"ok": False, "reason": "necessary_bounds", "bounds": bnd, "pages": []}
    if r <= 0 or d % r != 0:
        return {"ok": False, "reason": "sliding_requires_d_divisible_by_r", "pages": []}
    group_size = d // r
    n_groups = p
    need_n = n_groups * group_size
    if n < need_n:
        return {
            "ok": False,
            "reason": "insufficient_forms_for_sliding",
            "need_n": need_n,
            "have_n": n,
            "pages": [],
        }
    if n * r != p * d:
        return {
            "ok": False,
            "reason": "sliding_exact_freq_mismatch",
            "note": "N*r deve essere = P*d per frequenza esatta",
            "pages": [],
        }
    items = uniq[:need_n]
    groups = [items[i * group_size : (i + 1) * group_size] for i in range(n_groups)]
    pages: list[list[str]] = []
    for pi in range(p):
        block: list[str] = []
        for k in range(r):
            block.extend(groups[(pi + k) % n_groups])
        if len(block) != d or len(set(block)) != d:
            return {"ok": False, "reason": "sliding_internal_error", "page": pi, "pages": []}
        pages.append(block)
    return {
        "ok": True,
        "algorithm": "sliding_window_groups",
        "pages": pages,
        "n_forms_used": need_n,
        "exact_freq": r,
    }


def greedy_cap_pages(
    forms: list[str],
    *,
    n_pages: int,
    density: int,
    max_occ: int,
    prior_counts: Counter[str] | None = None,
    prior_sets: set[tuple[str, ...]] | None = None,
) -> dict[str, Any]:
    """Greedy: ogni pagina prende `density` forme con conteggio minimo < max_occ.

    prior_counts/prior_sets: uso globale tra famiglie (max_occ libro intero).
    """
    uniq = _norm(forms)
    n, p, d, r = len(uniq), int(n_pages), int(density), int(max_occ)
    bnd = necessary_bounds(n, d, p, r)
    if not bnd["ok"]:
        return {"ok": False, "reason": "necessary_bounds", "bounds": bnd, "pages": []}
    counts: Counter[str] = Counter(prior_counts or {})
    pages: list[list[str]] = []
    seen_sets: set[tuple[str, ...]] = set(prior_sets or ())
    for _ in range(p):
        eligible = [f for f in uniq if counts[f] < r]
        if len(eligible) < d:
            return {
                "ok": False,
                "reason": "cap_exhausted",
                "pages_built": len(pages),
                "counts": dict(counts),
                "pages": [],
            }
        eligible.sort(key=lambda f: (counts[f], f))
        chosen = eligible[:d]
        key = page_multiset(chosen)
        if key in seen_sets:
            # prova a variare: scambia coda con successive eleggibili
            rem = [f for f in eligible[d:] if f not in chosen]
            swapped = False
            for i in range(d - 1, -1, -1):
                for alt in rem:
                    trial = list(chosen)
                    trial[i] = alt
                    if len(set(trial)) != d:
                        continue
                    k2 = page_multiset(trial)
                    if k2 not in seen_sets:
                        chosen = trial
                        key = k2
                        swapped = True
                        break
                if swapped:
                    break
            if not swapped:
                return {
                    "ok": False,
                    "reason": "duplicate_page_unavoidable",
                    "pages_built": len(pages),
                    "pages": [],
                }
        seen_sets.add(key)
        for f in chosen:
            counts[f] += 1
        pages.append(list(chosen))
    return {
        "ok": True,
        "algorithm": "greedy_min_count_cap",
        "pages": pages,
        "freq": dict(counts),
        "max_freq": max(counts.values()) if counts else 0,
    }


def allocate_pages(
    forms: list[str],
    *,
    n_pages: int,
    density: int,
    max_occ: int = 1,
    prior_counts: Counter[str] | None = None,
    prior_sets: set[tuple[str, ...]] | None = None,
) -> dict[str, Any]:
    """Alloca pagine rispettando densita', unicita' e max_occ (anche globale)."""
    # Con prior globale lo sliding non conosce i conti: solo greedy.
    if not prior_counts and not prior_sets:
        slide = sliding_window_pages(
            forms, n_pages=n_pages, density=density, max_occ=max_occ
        )
        if slide.get("ok"):
            return slide
    else:
        slide = {"ok": False, "reason": "skipped_sliding_with_prior_global"}
    greed = greedy_cap_pages(
        forms,
        n_pages=n_pages,
        density=density,
        max_occ=max_occ,
        prior_counts=prior_counts,
        prior_sets=prior_sets,
    )
    if greed.get("ok"):
        greed["sliding_fallback_reason"] = slide.get("reason")
        return greed
    return {
        "ok": False,
        "reason": "allocation_failed",
        "sliding": slide,
        "greedy": greed,
        "pages": [],
    }


def abstract_fixture_gpt_100x60() -> dict[str, Any]:
    """Fixture astratta supervisore: 4 ruoli × 300 × 25 pagine × densita' 60, r=5."""
    roles = ("R0", "R1", "R2", "R3")
    per_role = 300
    n_pages_role = 25
    density = 60
    max_occ = 5
    out_pages: list[dict[str, Any]] = []
    meta: dict[str, Any] = {}
    for role in roles:
        forms = [f"{role}_e{i:03d}" for i in range(per_role)]
        alloc = sliding_window_pages(
            forms, n_pages=n_pages_role, density=density, max_occ=max_occ
        )
        if not alloc.get("ok"):
            return {"ok": False, "role": role, "alloc": alloc}
        for pi, forms_p in enumerate(alloc["pages"]):
            out_pages.append(
                {
                    "page_id": f"abs_{role}_{pi}",
                    "role": role,
                    "forms": forms_p,
                    "symbol": role,
                    "family_id": "ABSTRACT_FIXTURE",
                }
            )
        meta[role] = {
            "algorithm": alloc.get("algorithm"),
            "n_forms": per_role,
            "n_pages": n_pages_role,
            "density": density,
            "max_occ": max_occ,
        }
    return {
        "ok": True,
        "kind": "ABSTRACT_MATH_FIXTURE",
        "not_linguistic": True,
        "n_pages": len(out_pages),
        "density": density,
        "max_occ": max_occ,
        "n_forms_total": per_role * len(roles),
        "n_occurrences": len(out_pages) * density,
        "pages": out_pages,
        "meta": meta,
        "note": "Non stampare nel libro reale; solo test solver/verificatore",
    }


def typographic_capacity_estimate(*, page_area_mm2: float = 148 * 210 * 0.55) -> dict[str, Any]:
    """Stima grezza capacita' tipografica (separata dalla densita' linguistica)."""
    # ~5mm x 3mm per parola media a corpo leggibile: euristica, non garanzia
    per_word = 5.0 * 3.0
    est = int(math.floor(page_area_mm2 / per_word)) if per_word > 0 else 0
    return {
        "ok": True,
        "estimate_words": est,
        "note": "euristica tipografica; non implica parole linguisticamente compatibili",
    }
