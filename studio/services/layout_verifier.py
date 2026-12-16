"""Verificatore di layout indipendente dal generatore (036 REV.A).

Non importa mix_allocator per i controlli di validita': solo dati pagina.
"""
from __future__ import annotations

from collections import Counter
from typing import Any


def _cf(s: Any) -> str:
    return str(s or "").strip().casefold()


def page_multiset(forms: list[str]) -> tuple[str, ...]:
    return tuple(sorted(_cf(f) for f in forms))


def verify_layout(
    pages: list[dict[str, Any]],
    *,
    density: int,
    max_occ: int,
    n_pages_expected: int | None = None,
) -> dict[str, Any]:
    """Controlla densita', unicita' intra-pagina, pagine duplicate, cap globale, id."""
    issues: list[dict[str, Any]] = []
    dens = int(density)
    cap = int(max_occ)
    ids: list[str] = []
    id_seen: set[str] = set()
    global_freq: Counter[str] = Counter()
    lexical_seen: dict[tuple[str, ...], str] = {}

    for p in pages:
        pid = str(p.get("page_id") or "")
        ids.append(pid)
        if not pid:
            issues.append({"code": "empty_page_id", "page": p})
        elif pid in id_seen:
            issues.append({"code": "duplicate_page_id", "page_id": pid})
        else:
            id_seen.add(pid)

        forms = [_cf(x) for x in (p.get("forms") or [])]
        if dens > 0 and len(forms) != dens:
            issues.append(
                {
                    "code": "density_mismatch",
                    "page_id": pid,
                    "got": len(forms),
                    "expected": dens,
                }
            )
        if len(forms) != len(set(forms)):
            issues.append({"code": "within_page_duplicate", "page_id": pid})
        if any(not f for f in forms):
            issues.append({"code": "empty_form", "page_id": pid})

        key = page_multiset(forms)
        fam = str(p.get("family_id") or "")
        sym = str(p.get("symbol") or "")
        full_key = (fam, sym, key)
        # unicita' lessicale globale (stesso multiset = doppione libro)
        if key in lexical_seen:
            issues.append(
                {
                    "code": "duplicate_lexical_page",
                    "page_id": pid,
                    "same_as": lexical_seen[key],
                }
            )
        else:
            lexical_seen[key] = pid
        _ = full_key  # reserved for path-aware audits
        for f in forms:
            global_freq[f] += 1

    if n_pages_expected is not None and len(pages) != int(n_pages_expected):
        issues.append(
            {
                "code": "page_count_mismatch",
                "got": len(pages),
                "expected": int(n_pages_expected),
            }
        )

    over_cap = {f: c for f, c in global_freq.items() if c > cap}
    if over_cap:
        issues.append(
            {
                "code": "max_occ_violated",
                "n_forms": len(over_cap),
                "examples": dict(list(over_cap.items())[:12]),
                "cap": cap,
            }
        )

    empty_domain = dens > 0 and len(pages) == 0
    if empty_domain:
        issues.append({"code": "empty_pages"})

    ok = len(issues) == 0
    return {
        "ok": ok,
        "LAYOUT_VALID": ok,
        "status": "FEASIBLE" if ok else "FAIL",
        "issues": issues,
        "pages_n": len(pages),
        "density_requested": dens,
        "density_effective_min": min((len(p.get("forms") or []) for p in pages), default=0),
        "density_effective_max": max((len(p.get("forms") or []) for p in pages), default=0),
        "unique_forms": len(global_freq),
        "max_freq": max(global_freq.values()) if global_freq else 0,
        "freq_histogram_top": global_freq.most_common(8),
        "verifier": "layout_verifier_v1",
        "independent_of_generator": True,
    }


def reproduce_gpt_counterexample_distinct_combos() -> dict[str, Any]:
    """Controesempio supervisore: 27 forme, 26 pagine, d=2, max_occ=5."""
    from itertools import combinations

    forms = [f"f{i:02d}" for i in range(27)]
    need = 26
    density = 2
    max_occ = 5
    # vecchio generatore (itertools): ripete il primo elemento
    old: list[list[str]] = []
    for combo in combinations(forms, density):
        old.append(list(combo))
        if len(old) >= need:
            break
    freq = Counter()
    for pg in old:
        for f in pg:
            freq[f] += 1
    first = forms[0]
    return {
        "old_first_form": first,
        "old_first_count": freq[first],
        "old_violates_max_occ": freq[first] > max_occ,
        "max_occ": max_occ,
        "note": "distinct_combos itertools ripete sistematicamente il primo elemento",
    }
