"""Confronto profili P1/P2/P3 su unita periodica ABCD (non adotta P1 come contratto)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from architecture.p1_ring_experiment import FAM, ORDER, build_book, enumerate_horizon  # noqa: E402
from expansion.closed_imp import closed_imp  # noqa: E402
from mcheck.analyze_k03 import editorial_gate  # noqa: E402
from mcheck.independent_enum_v2 import enumerate_p3  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402


def p3_on_one_period() -> dict:
    """P3 sul multinsieme di una sola unita ABCD (10 occ): NON e il libro 100p."""
    forms = FAM["A"] + FAM["B"] + FAM["C"] + FAM["D"]
    occ = [{"occ_id": f"o{i}", "form": f} for i, f in enumerate(forms)]
    e = enumerate_p3(occ, editorial_gate(closed_imp, 3), 3)
    return {"forms_n": len(forms), "M4": e["M4_status"], "B": e.get("B"), "note": "P3 su 10 forme di una unita; N=10 > capacita frozen N=4"}


def p3_free_small_book() -> dict:
    """P3 su libro con 1 occ per famiglia (4 forme) — SAT noto."""
    forms = ["respira", "qui", "ora", "piano"]
    e = enumerate_p3(
        [{"occ_id": f"o{i}", "form": f} for i, f in enumerate(forms)],
        editorial_gate(closed_imp, 3), 3,
    )
    return {"M4": e["M4_status"], "B": e.get("B")}


def same_page_revisit_bound() -> dict:
    """Se una pagina ha >=H occ e P3 puo restare sulla pagina, serve chiusura in ogni seq H della pagina."""
    H = 4
    page_A = FAM["A"]  # 4 occ stessa pagina
    gated = editorial_gate(closed_imp, 3)
    bad = 0
    total = 0
    import itertools
    for seq in itertools.permutations(page_A, H):
        total += 1
        if not any(gated(list(seq)[:k]) == TRUE for k in range(1, H + 1)):
            bad += 1
    return {
        "H": H,
        "page_family": "A",
        "sequences": total,
        "bad_within_page": bad,
        "page_isolated_valid_for_H": bad == 0,
        "necessary_not_sufficient": True,
    }


def repetition_bound() -> dict:
    """m[w] <= H-1 se w^H non chiude; N <= |V|*(H-1) se vale per tutte."""
    H = 4
    gated = editorial_gate(closed_imp, 3)
    forms = sorted({f for fs in FAM.values() for f in fs})
    bounds = {}
    for w in forms:
        closes = any(gated([w] * k) == TRUE for k in range(1, H + 1))
        bounds[w] = {"wH_closes": closes, "m_max_necessary": None if closes else H - 1}
    all_need = all(v["m_max_necessary"] is not None for v in bounds.values())
    return {
        "H": H,
        "premise_N_ge_H": True,
        "per_form": bounds,
        "if_all_forms_nonself_closing": {
            "N_max": len(forms) * (H - 1) if all_need else None,
            "applies": all_need,
        },
    }


def main() -> int:
    book4 = build_book(4)
    p1 = enumerate_horizon(book4, 4)
    report = {
        "profiles": {
            "P1_RING_FIXED_EXPERIMENTAL": {
                "rules": "anello, direzione fissa, no rivisita immediata pagina, adiacenza",
                "unit4_paths": p1["paths"],
                "failed": p1["failed"],
                "B": p1["B"],
                "preserves": ["certificabilita locale periodica", "B=4 su orizzonte 4"],
                "sacrifices": ["liberta P3", "rivisita pagina", "cambio direzione"],
                "reader_experience": "piu vincolato, ancora esplorabile",
                "product_contract": "NON adottato senza decisione autoriale",
            },
            "P1_LINEAR_FIXED": {
                "rules": "lineare, direzione fissa, estremita bloccano",
                "status": "STUDY",
                "risk": "giunzioni alle estremita possono creare BAD_H",
            },
            "P2_ADJACENT": {
                "rules": "cambio direzione ammesso; rischio rimbalzo 2 pagine",
                "status": "STUDY",
                "risk": "rimbalzo puo saturare famiglia senza IMP",
            },
            "P3_FREE": {
                "rules": "qualsiasi pagina/occorrenza",
                "small_N4": p3_free_small_book(),
                "one_period_N10": p3_on_one_period(),
                "status": "obiettivo ricerca; N10 unita M4_FALSE nel frozen 019",
            },
        },
        "necessary_conditions_P3": {
            "repetition": repetition_bound(),
            "same_page_revisit": same_page_revisit_bound(),
            "adverse_family": "se F non chiude entro H, m(F)<H necessario in P3",
        },
        "p1_does_not_imply_p3": True,
    }
    (ROOT / "results" / "NAVIGATION_PROFILES_021.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "p1_unit_fail": p1["failed"],
        "p3_N4": report["profiles"]["P3_FREE"]["small_N4"],
        "p3_period10": report["profiles"]["P3_FREE"]["one_period_N10"],
        "pageA_isolated_ok": report["necessary_conditions_P3"]["same_page_revisit"]["page_isolated_valid_for_H"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
