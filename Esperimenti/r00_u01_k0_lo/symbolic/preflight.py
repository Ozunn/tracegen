"""Preflight diversita' lessicale + bound teorici + validazione pagine reali."""
from __future__ import annotations

import math
from collections import Counter
from typing import Any

from symbolic.combinatorics import comb, jaccard, page_set_key


def preflight_symbol(
    vocab: list[str],
    pages_forms: list[list[str]],
    *,
    d: int,
    r_max: int,
) -> dict[str, Any]:
    """
    Distingue:
      - bound teorici (N forme distinte, P_max, ceil(P*d/r));
      - validazione delle pagine effettivamente generate;
      - lessico dichiarato vs stampato.
    """
    dup_vocab_entries = len(vocab) - len(set(vocab))
    n = len(set(vocab))  # N = forme distinte
    vocab_set = set(vocab)
    p_symbol = len(pages_forms)
    p_max = comb(n, d)
    need_n = math.ceil(p_symbol * d / r_max) if r_max > 0 and p_symbol > 0 else (
        None if r_max <= 0 else 0
    )
    theoretical = {
        "N_ge_d": n >= d,
        "P_le_Pmax": p_symbol <= p_max,
        "N_ge_ceil_Pd_r": need_n is not None and n >= need_n,
        "has_pages": p_symbol > 0,
        "product_slot_nonempty": n > 0,
    }
    keys = [page_set_key(f) for f in pages_forms]
    dup_sets = len(keys) - len(set(keys))
    internal_dups = any(len(f) != len(set(f)) for f in pages_forms)
    wrong_d = any(len(f) != d for f in pages_forms)
    outside = [w for pf in pages_forms for w in pf if w not in vocab_set]
    printed = [w for pf in pages_forms for w in pf]
    freq = Counter(printed)
    max_freq = max(freq.values()) if freq else 0
    r_respected = (max_freq <= r_max) if (r_max >= 0 and printed) else (p_symbol == 0)
    unused_declared = sorted(vocab_set - set(printed))
    undeclared_printed = sorted(set(printed) - vocab_set)
    actual = {
        "no_duplicate_page_sets": dup_sets == 0,
        "no_internal_duplicates": not internal_dups,
        "density_equals_d": not wrong_d if p_symbol else False,
        "no_forms_outside_vocab": not outside,
        "max_freq_le_r_max": r_respected if p_symbol else False,
        "printed_subset_of_declared": not undeclared_printed,
        "pages_nonempty": p_symbol > 0,
    }
    jacs = []
    for i in range(len(pages_forms)):
        for j in range(i + 1, len(pages_forms)):
            jacs.append(jaccard(pages_forms[i], pages_forms[j]))
    all_ok = all(theoretical.values()) and all(actual.values()) and dup_vocab_entries == 0
    return {
        "N": n,
        "N_declared_raw": len(vocab),
        "duplicate_vocab_entries": dup_vocab_entries,
        "declared_vocab": list(vocab),
        "printed_vocab": sorted(set(printed)),
        "d": d,
        "P_symbol": p_symbol,
        "P_max": p_max,
        "r_max": r_max,
        "N_required_by_r": need_n,
        "checks_theoretical": theoretical,
        "checks_actual_pages": actual,
        "checks": {**theoretical, **actual, "no_duplicate_vocab_entries": dup_vocab_entries == 0},
        "all_necessary_ok": all_ok,
        "duplicate_page_sets": dup_sets,
        "internal_duplicates": internal_dups,
        "wrong_density": wrong_d,
        "forms_outside_vocab": outside,
        "undeclared_printed": undeclared_printed,
        "unused_declared_vocab": unused_declared,
        "freq_per_form": dict(freq),
        "max_freq": max_freq,
        "jaccard_pairs": jacs,
        "jaccard_mean": (sum(jacs) / len(jacs)) if jacs else None,
        "jaccard_max": max(jacs) if jacs else None,
        "NOTE": (
            "N=forme distinte; dichiarato!=stampato; "
            "pagine vuote e prodotto vuoto non validi; "
            "max_freq reale deve rispettare r_max"
        ),
    }


def preflight_book(symbol_reports: dict[str, dict], product_n: int) -> dict[str, Any]:
    """Libro senza report di simbolo non e' valido (all([]) non deve passare)."""
    if not symbol_reports:
        return {
            "symbols": {},
            "product_theoretical": product_n,
            "product_nonempty": product_n > 0,
            "symbols_nonempty": False,
            "preflight_pass": False,
            "reason": "empty_symbol_reports",
        }
    ok = (
        all(r.get("all_necessary_ok") for r in symbol_reports.values())
        and product_n > 0
        and len(symbol_reports) > 0
    )
    return {
        "symbols": symbol_reports,
        "product_theoretical": product_n,
        "product_nonempty": product_n > 0,
        "symbols_nonempty": True,
        "preflight_pass": ok,
    }
