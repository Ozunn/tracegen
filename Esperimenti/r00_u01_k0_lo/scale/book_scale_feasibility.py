"""Dimensionamento 100-200 pagine vs capacita linguaggio frozen 019."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from expansion.closed_imp import TAGS  # noqa: E402

OUT = ROOT / "results"


def main() -> int:
    vocab_n = len(TAGS["forms"])
    max_sat_n = 4  # proven in domain: N=5 → 0 SAT
    sat_n4 = 24
    pages_list = [100, 150, 200]
    density = [10, 20, 30, 50, 100]
    H_list = [4, 6, 8, 12]
    scenarios = []
    for pages in pages_list:
        for d in density:
            N = pages * d
            # bound due famiglie disgiunte (se applicabile): B >= ceil(N/2)+1
            b_disjoint = math.ceil(N / 2) + 1
            feasible_current = N <= max_sat_n
            scenarios.append({
                "pages": pages,
                "occ_per_page": d,
                "N_occurrences": N,
                "vocab_forms_available": vocab_n,
                "multiplicity_if_uniform": round(N / vocab_n, 2),
                "capacity_proven_max_N_M4": max_sat_n,
                "feasible_in_frozen_019_M4": feasible_current,
                "lower_bound_B_if_two_disjoint_families": b_disjoint,
                "H_experimental": H_list,
                "gap_occurrences": N - max_sat_n,
                "verification_note": "N! non enumerabile; serve DP/BAD_H; frozen 019 non scala",
            })

    report = {
        "product_target": {
            "title": "L'ORACOLO DELLE TRACCE",
            "pages_min": 100,
            "pages_target": 200,
            "density": "non definitiva",
            "design": "decisione autoriale",
        },
        "current_language": {
            "name": "probe019_imp_adv_frozen",
            "forms": vocab_n,
            "max_N_with_M4_TRUE": max_sat_n,
            "sat_configs_N4": sat_n4,
            "sat_configs_N5": 0,
            "status": "UNSAT_PROVEN_IN_DOMAIN for N>=5",
        },
        "bottlenecks": [
            "Chiusure solo len 3-4",
            "Un solo IMP per chiusura",
            "ADV tipi disgiunti senza ripetizione di categoria",
            "Solo 3 tipi ADV (LOC/TEMP/MANNER) nel modello probe",
            "Probe closed_imp non ancora LexDB/G2 completo",
        ],
        "extensions_that_could_unlock": [
            "Forme multifunzione (stessa surface, famiglie diverse)",
            "Piu predicati / chiusure nominali ammissibili",
            "Chiusure di lunghezza >4 con G1-G3 coerenti",
            "Ripetizioni di categoria ADV se semanticamente licenziate",
            "Integrazione IMP/ADV in LexDB + firme G2",
        ],
        "scenarios": scenarios,
        "distance_summary": {
            "min_book_occ_at_10pp": 1000,
            "proven_capacity_occ": 4,
            "orders_of_magnitude_gap": "circa 250x-50000x a seconda densita",
            "P3_preserved": True,
            "P3_weakened": False,
        },
    }
    (OUT / "BOOK_SCALE_FEASIBILITY.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    md = [
        "# BOOK_SCALE_FEASIBILITY",
        "",
        "Prodotto: L'ORACOLO DELLE TRACCE — 100 (min) / ~200 (target) pagine. Densita NON approvata.",
        "",
        "## Capacita attuale (frozen 019)",
        f"- Forme: {vocab_n}",
        f"- N massimo con M4_TRUE: **{max_sat_n}**",
        "- N=5: 0 SAT / 2002 (UNSAT_PROVEN_IN_DOMAIN nello spazio)",
        "",
        "## Distanza",
        "- Anche a 100 pagine × 10 occ/pagina = 1000 occorrenze.",
        "- Capacita dimostrata: 4 occorrenze.",
        "- Il linguaggio probe non e vicino al libro finale.",
        "",
        "## Cosa sblocca",
        "- Multifunzione, piu predicati, chiusure piu lunghe, LexDB unificato.",
        "- Verifica compatta + vincoli BAD_H (non N!).",
        "",
        "## P3",
        "Non indebolito in questo mandato. Eventuali compromessi: decisione autoriale.",
        "",
    ]
    for s in scenarios:
        if s["occ_per_page"] in (10, 50) and s["pages"] in (100, 200):
            md.append(
                f"- {s['pages']}p × {s['occ_per_page']}/p = N={s['N_occurrences']}: "
                f"feasible_019={s['feasible_in_frozen_019_M4']}, gap={s['gap_occurrences']}"
            )
    (OUT / "BOOK_SCALE_FEASIBILITY.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps({"max_N": max_sat_n, "gap_100x10": 1000 - max_sat_n, "scenarios": len(scenarios)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
