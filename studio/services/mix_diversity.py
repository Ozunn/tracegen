"""Invarianti diversita' Mix — bound necessari e controllo pagine effettive."""
from __future__ import annotations

import math
from itertools import combinations
from typing import Any


def comb(n: int, k: int) -> int:
    if k < 0 or n < 0 or k > n:
        return 0
    return int(math.comb(n, k))


def necessary_bounds(n_forms: int, density: int, n_pages_role: int, max_occ: int = 1) -> dict[str, Any]:
    """N>=d; P<=C(N,d); P*d<=N*r. Necessarie, non sempre sufficienti."""
    n, d, p, r = int(n_forms), int(density), int(n_pages_role), int(max_occ)
    c = comb(n, d)
    checks = {
        "N_ge_d": n >= d,
        "P_le_CNd": p <= c,
        "Pd_le_Nr": (p * d) <= (n * r) if r > 0 else False,
    }
    ok = all(checks.values())
    need_forms = d
    if p > 0 and d > 0 and r > 0:
        # stima grezza forme minime per occorrenza
        need_forms = max(d, int(math.ceil((p * d) / r)))
    return {
        "ok": ok,
        "N": n,
        "d": d,
        "P": p,
        "r": r,
        "C_Nd": c,
        "checks": checks,
        "need_forms_min_est": need_forms,
        "message": None
        if ok
        else (
            f"Patrimonio insufficiente: N={n} d={d} P={p} C(N,d)={c}. "
            f"Servono almeno ~{need_forms} forme distinte lock-pass (r={r})."
        ),
    }


def page_multiset(forms: list[str]) -> tuple[str, ...]:
    return tuple(sorted((f or "").lower() for f in forms))


def audit_pages(
    pages: list[dict],
    *,
    density: int,
    max_occ: int | None = None,
) -> dict[str, Any]:
    within = []
    for p in pages:
        forms = [str(x).lower() for x in (p.get("forms") or [])]
        if len(forms) != density:
            within.append({"page_id": p.get("page_id"), "reason": "density_mismatch", "forms": forms})
        if len(forms) != len(set(forms)):
            within.append({"page_id": p.get("page_id"), "reason": "within_page_duplicate", "forms": forms})
    seen: dict[tuple, str] = {}
    dup_pages = []
    for p in pages:
        key = page_multiset(list(p.get("forms") or []))
        if key in seen:
            dup_pages.append({"page_id": p.get("page_id"), "same_as": seen[key], "key": list(key)})
        else:
            seen[key] = str(p.get("page_id"))
    freq_issues: list[dict[str, Any]] = []
    if max_occ is not None:
        from collections import Counter

        freq: Counter[str] = Counter()
        for p in pages:
            for f in (p.get("forms") or []):
                freq[str(f).lower()] += 1
        over = {f: c for f, c in freq.items() if c > int(max_occ)}
        if over:
            freq_issues.append(
                {
                    "reason": "max_occ_violated",
                    "cap": int(max_occ),
                    "examples": dict(list(over.items())[:12]),
                }
            )
    return {
        "ok": len(within) == 0 and len(dup_pages) == 0 and len(freq_issues) == 0,
        "within_page_issues": within,
        "duplicate_pages": dup_pages,
        "frequency_issues": freq_issues,
        "unique_lexical_sets": len(seen),
        "pages_n": len(pages),
    }


def distinct_combos(
    forms: list[str],
    density: int,
    need: int,
    *,
    max_occ: int | None = None,
) -> list[list[str]] | None:
    """DEPRECATED per produzione: preferire mix_allocator.allocate_pages.

    Conservata per compatibilita' test; se max_occ e' dato usa l'allocatore.
    """
    if max_occ is not None:
        from studio.services.mix_allocator import allocate_pages

        res = allocate_pages(
            list(forms), n_pages=int(need), density=int(density), max_occ=int(max_occ)
        )
        if not res.get("ok"):
            return None
        return list(res.get("pages") or [])
    uniq = list(dict.fromkeys(forms))
    if len(uniq) < density:
        return None
    out: list[list[str]] = []
    for combo in combinations(uniq, density):
        out.append(list(combo))
        if len(out) >= need:
            return out
    return out if len(out) >= need else None


def interleave_pages(pages: list[dict]) -> list[dict]:
    """Mescola a livello pagina (non solo blocchi da 4)."""
    by_fam: dict[str, list[dict]] = {"A": [], "B": []}
    for p in pages:
        key = "A" if str(p.get("page_id") or "").startswith("pg_A_") else "B"
        by_fam[key].append(p)
    mixed: list[dict] = []
    i = j = 0
    while i < len(by_fam["A"]) or j < len(by_fam["B"]):
        if i < len(by_fam["A"]):
            mixed.append(by_fam["A"][i])
            i += 1
        if j < len(by_fam["B"]):
            mixed.append(by_fam["B"][j])
            j += 1
    return mixed
