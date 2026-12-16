"""Limiti di diversita pagine nel linguaggio 019 (dimostrazioni verificabili)."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from expansion.closed_imp import closed_imp  # noqa: E402
from mcheck.analyze_k03 import editorial_gate  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402

FAM = {
    "IMP": ["respira", "ascolta", "osserva", "cambia"],
    "LOC": ["qui", "dentro"],
    "TEMP": ["ora", "ancora", "oggi"],
    "MANNER": ["piano"],
}


def nonempty_subsets(items: list[str]) -> list[frozenset]:
    out = []
    for r in range(1, len(items) + 1):
        for comb in itertools.combinations(items, r):
            out.append(frozenset(comb))
    return out


def prove_max_monofamily_pages() -> dict:
    counts = {k: (2 ** len(v) - 1) for k, v in FAM.items()}
    total = sum(counts.values())
    expected = (15 + 3 + 7 + 1)
    pages = []
    for fam, forms in FAM.items():
        for s in nonempty_subsets(forms):
            pages.append({"family": fam, "multiset": sorted(s)})
    # uniqueness by frozenset
    uniq = {frozenset(p["multiset"]) for p in pages}
    return {
        "claim": "max DUPLICATE-free monofamily nonempty pages = 26",
        "per_family_nonempty": counts,
        "total": total,
        "expected_26": expected,
        "verified": total == 26 == expected == len(uniq),
        "note": "permutazioni grafiche non creano nuovi contenuti",
    }


def prove_mixed_three_pages_p1_trap() -> dict:
    """
    Con 4 famiglie disgiunte, 3 pagine consecutive ciascuna con >=2 categorie:
    almeno due pagine condividono una categoria.
    In P1 il lettore puo scegliere due forme della stessa categoria
    e non recuperare entro H=4 con chiusure 019 (categorie distinte).
    """
    cats = ["IMP", "LOC", "TEMP", "MANNER"]
    # pigeonhole: 3 pages * 2 cats = 6 cat-slots, only 4 cats => share
    pigeon = {
        "pages": 3,
        "min_cats_per_page": 2,
        "slots": 6,
        "families": 4,
        "must_share_category": True,
    }
    # concrete counterexample path under P1-like adjacency of 3 mixed pages
    # Page0: respira,qui ; Page1: ascolta,ora ; Page2: osserva,piano
    # Direction forward: choose qui (LOC), ora (TEMP), piano (MANNER), then need IMP but
    # if we pick two LOC somehow... Better: pages share LOC
    # P0: respira,qui  P1: dentro,ora  P2: ascolta,piano  — LOC on P0 and P1
    # Path: qui -> dentro -> ora -> piano  (LOC,LOC,TEMP,MANNER) no IMP, no close
    gated = editorial_gate(closed_imp, 3)
    path = ["qui", "dentro", "ora", "piano"]
    hits = [k for k in range(1, 5) if gated(path[:k]) == TRUE]
    return {
        "pigeonhole": pigeon,
        "example_pages": [
            {"forms": ["respira", "qui"], "cats": ["IMP", "LOC"]},
            {"forms": ["dentro", "ora"], "cats": ["LOC", "TEMP"]},
            {"forms": ["ascolta", "piano"], "cats": ["IMP", "MANNER"]},
        ],
        "adversarial_path": path,
        "closures_within_H4": hits,
        "unrecoverable_within_H4": len(hits) == 0,
        "domain": "019 disjoint families, distinct-cat closures, Hmax=4, no multifunction",
        "not_generalized_to": ["multifunction", "longer closures"],
    }


def main() -> int:
    a = prove_max_monofamily_pages()
    b = prove_mixed_three_pages_p1_trap()
    report = {"monofamily_max": a, "mixed_p1_trap": b, "ok": a["verified"] and b["unrecoverable_within_H4"]}
    (ROOT / "results" / "PAGE_DIVERSITY_LIMITS_022.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"ok": report["ok"], "max_mono_pages": a["total"], "trap": b["unrecoverable_within_H4"]}, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
