"""Verifica prodotto Mix — PASS integrale solo con coverage full."""
from __future__ import annotations

from typing import Any, Callable

CancelFn = Callable[[], bool]


def verify_family_product(
    fam_id: str,
    lex: dict[str, list[str]],
    path: list[str],
    *,
    cancel: CancelFn | None = None,
    max_full: int = 81,
) -> dict[str, Any]:
    from symbolic.family_contract import load_family
    from symbolic.verify_trace import verify_trace

    loaded = load_family(fam_id)
    if not loaded.get("ok"):
        return {"family_id": fam_id, "status": "UNKNOWN", "reason": "family", "coverage": "none"}
    fam = dict(loaded["verify"])
    fam["lexica"] = {k: list(v) for k, v in lex.items()}
    pools = [list(lex[s]) for s in path]
    theoretical = 1
    for p in pools:
        theoretical *= max(len(p), 0)
    if theoretical == 0:
        return {
            "family_id": fam_id,
            "status": "FAIL",
            "reason": "empty_product",
            "theoretical": 0,
            "checked": 0,
            "coverage": "none",
            "pass_machine": 0,
            "fail": 0,
            "other": 0,
        }
    # limiti prima di materializzare
    if theoretical > max_full:
        # campione dichiarato: NON puo' diventare PASS integrale
        step = max(1, theoretical // max_full)
        sample_idx = list(range(0, theoretical, step))[:max_full]
        # costruisci tuple per indici senza product completo
        sizes = [len(p) for p in pools]

        def nth_tuple(n: int) -> list[str]:
            out = []
            rem = n
            for i, sz in enumerate(sizes):
                prod_rest = 1
                for s2 in sizes[i + 1 :]:
                    prod_rest *= s2
                ix = rem // prod_rest
                rem = rem % prod_rest
                out.append(pools[i][ix])
            return out

        n_pass = n_fail = n_other = 0
        fails: list[dict[str, Any]] = []
        for n in sample_idx:
            if cancel and cancel():
                return {"family_id": fam_id, "status": "CANCELLED", "cancelled": True}
            tup = nth_tuple(n)
            vr = verify_trace(list(tup), path, family=fam)
            st = vr.get("overall_machine")
            if st == "PASS_MACHINE":
                n_pass += 1
            elif st == "FAIL":
                n_fail += 1
                if len(fails) < 8:
                    fails.append(
                        {
                            "surface": " ".join(tup),
                            "overall": st,
                            "valence": (vr.get("valence") or {}).get("status"),
                        }
                    )
            else:
                n_other += 1
        return {
            "family_id": fam_id,
            "theoretical": theoretical,
            "checked": len(sample_idx),
            "coverage": "sampled",
            "pass_machine": n_pass,
            "fail": n_fail,
            "other": n_other,
            "fail_samples": fails,
            "path": list(path),
            "status": "PARTIAL",
            "integral": False,
            "note": "campione: non equivale a PASS integrale",
        }

    from itertools import product

    combos = list(product(*pools))
    n_pass = n_fail = n_other = 0
    fails = []
    for tup in combos:
        if cancel and cancel():
            return {"family_id": fam_id, "status": "CANCELLED", "cancelled": True}
        vr = verify_trace(list(tup), path, family=fam)
        st = vr.get("overall_machine")
        if st == "PASS_MACHINE":
            n_pass += 1
        elif st == "FAIL":
            n_fail += 1
            if len(fails) < 8:
                fails.append(
                    {
                        "surface": " ".join(tup),
                        "overall": st,
                        "valence": (vr.get("valence") or {}).get("status"),
                    }
                )
        else:
            n_other += 1
    integral = n_fail == 0 and n_other == 0 and n_pass == theoretical and theoretical > 0
    return {
        "family_id": fam_id,
        "theoretical": theoretical,
        "checked": theoretical,
        "coverage": "full",
        "pass_machine": n_pass,
        "fail": n_fail,
        "other": n_other,
        "fail_samples": fails,
        "path": list(path),
        "status": "PASS" if integral else ("FAIL" if n_fail else "PARTIAL"),
        "integral": integral,
    }
