"""Motore Mix build_book (036 REV.A). Feasibility in mix_feasibility."""
from __future__ import annotations

import random
from collections import Counter
from typing import Any, Callable

from studio.services.layout_verifier import verify_layout
from studio.services.mix_allocator import allocate_pages
from studio.services.mix_diversity import (
    audit_pages,
    interleave_pages,
    necessary_bounds,
    page_multiset,
)
from studio.services.mix_feasibility import (
    FAMILIES,
    _eligible_by_symbol,
    _mix_int,
    _order_by_bias,
    _weight_role,
    feasibility,
    pool_by_role,
)
from studio.services.mix_verify import verify_family_product

# re-export API usata da gate/test/mix_service
from studio.services.mix_feasibility import (  # noqa: F401
    DENSITY_SOFT_WARN,
    N_PAGES_MAX,
    ROLE_BIAS_KEY,
    feasibility,
    plan_pages,
)

CancelFn = Callable[[], bool]


def build_book(
    tokens: list[dict],
    mix: dict,
    *,
    seed: int = 35,
    cancel: CancelFn | None = None,
) -> dict[str, Any]:
    feas = feasibility(tokens, mix)
    if not feas.get("possible"):
        return {"ok": False, "status": "BLOCKED", **feas}
    if cancel and cancel():
        return {"ok": False, "status": "CANCELLED", "cancelled": True}

    density = int(feas["density"])
    max_occ = max(1, int(feas.get("max_occ") or _mix_int(mix, "max_occ", 1)))
    plan = feas["plan"]
    pools = pool_by_role(tokens)
    rng = random.Random(int(seed))
    lexica: dict[str, dict[str, list[str]]] = {}
    pages: list[dict] = []
    idx = 0
    # Conti globali: A e B condividono pool; max_occ e' sul libro intero.
    global_counts: Counter[str] = Counter()
    global_sets: set[tuple[str, ...]] = set()

    for fam in FAMILIES:
        key = fam["key"]
        nset = plan["sets_a"] if key == "A" else plan["sets_b"]
        if nset <= 0:
            continue
        el = _eligible_by_symbol(pools, fam)
        if not el.get("ok"):
            return {"ok": False, "status": el.get("status") or "BLOCKED", **el}
        eligible = el["eligible"]
        path = fam["path"]
        page_forms: dict[str, list[list[str]]] = {}
        lex_union: dict[str, list[str]] = {}
        for sym, role in fam["roles"].items():
            ordered = _order_by_bias(eligible[sym], _weight_role(mix, role), rng)
            alloc = allocate_pages(
                ordered,
                n_pages=nset,
                density=density,
                max_occ=max_occ,
                prior_counts=global_counts,
                prior_sets=global_sets,
            )
            if not alloc.get("ok"):
                bnd = necessary_bounds(len(ordered), density, nset, max_occ)
                return {
                    "ok": False,
                    "status": "BLOCKED",
                    "reason": "insufficient_allocation",
                    "message": bnd.get("message") or alloc.get("reason"),
                    "bottleneck": {
                        "family": fam["id"],
                        "symbol": sym,
                        "alloc": alloc,
                        **bnd,
                    },
                }
            combos = list(alloc.get("pages") or [])
            page_forms[sym] = combos
            for c in combos:
                global_sets.add(page_multiset(c))
                for f in c:
                    global_counts[str(f).casefold()] += 1
            union: list[str] = []
            for c in combos:
                for f in c:
                    if f not in union:
                        union.append(f)
            lex_union[sym] = union
        lexica[key] = lex_union
        for s in range(nset):
            for sym in path:
                pages.append(
                    {
                        "page_id": f"pg_{key}_{sym}_{s}_{idx}",
                        "family_id": fam["id"],
                        "symbol": sym,
                        "path": list(path),
                        "forms": list(page_forms[sym][s]),
                        "set_index": s,
                        "occurrence_id": f"occ_{key}_{sym}_{s}",
                        "experimental": True,
                    }
                )
                idx += 1
            if cancel and cancel():
                return {"ok": False, "status": "CANCELLED", "cancelled": True}

    mixed = interleave_pages(pages)
    expected = _mix_int(mix, "n_pages", 0)
    if len(mixed) != expected:
        return {
            "ok": False,
            "status": "FAIL",
            "reason": "page_count_mismatch",
            "got": len(mixed),
            "expected": expected,
        }
    aud = audit_pages(mixed, density=density, max_occ=max_occ)
    indep = verify_layout(
        mixed, density=density, max_occ=max_occ, n_pages_expected=expected
    )
    if not aud.get("ok") or not indep.get("ok"):
        return {
            "ok": False,
            "status": "FAIL",
            "reason": "diversity_invariant_violated",
            "audit": aud,
            "independent_verify": indep,
            "message": "Pagine con ripetizioni, densita' errata, max_occ o id duplicati.",
            "LAYOUT_VALID": False,
        }
    checks = []
    integral = True
    for fam in FAMILIES:
        if fam["key"] not in lexica:
            continue
        ch = verify_family_product(
            fam["id"], lexica[fam["key"]], fam["path"], cancel=cancel
        )
        checks.append(ch)
        if ch.get("status") != "PASS" or ch.get("coverage") != "full":
            integral = False
        if cancel and cancel():
            return {"ok": False, "status": "CANCELLED", "cancelled": True}
    return {
        "ok": True,
        "status": "PASS" if integral else "PARTIAL",
        "book_valid": integral,
        "book_machine_integral": integral,
        "pages": mixed,
        "pages_n": len(mixed),
        "lexica": lexica,
        "checks": checks,
        "feasibility": feas,
        "audit": aud,
        "independent_verify": indep,
        "LAYOUT_VALID": True,
        "seed": seed,
        "mix": {
            "n_pages": expected,
            "density": density,
            "max_occ": max_occ,
            "family_balance": plan.get("balance"),
            "words_per_page": _mix_int(mix, "words_per_page", density),
        },
        "experimental": True,
        "CERTIFIED": False,
        "note": "PASS solo con verifica full senza FAIL; PARTIAL se campione/UNKNOWN",
    }
