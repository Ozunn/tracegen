"""Laboratorio 030 REV.B: preflight, profili, matrice, capacita', diagnosi."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "p3c" / "results"
CAND = ROOT / "p3c" / "candidates"

from lexmath.all_start_core import all_start_core, all_start_core_min_starts  # noqa: E402
from lexmath.capacity import annotate_frequency_floors, capacity_bounds, contexts_violating  # noqa: E402
from lexmath.catalog_load import candidate_formulations, editorial_library, preserved_with_internal_dup  # noqa: E402
from lexmath.context_matrix import build_context_matrix  # noqa: E402
from lexmath.diagnosis import diagnose  # noqa: E402
from lexmath.inverse_candidates import propose_candidates  # noqa: E402
from lexmath.linguistic_profiles import build_linguistic_cards  # noqa: E402
from lexmath.math_profiles import profiles_for_catalog  # noqa: E402


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    CAND.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    library = editorial_library()
    sentences = candidate_formulations(no_internal_dup=True)
    preserved_dup = preserved_with_internal_dup()
    core, hist = all_start_core(sentences)
    core2, hist2 = all_start_core_min_starts(sentences, min_start_concepts=3)

    # fixture positive + multi-iter
    fix_pos = [("a", "b", "c"), ("b", "c", "a"), ("c", "a", "b")]
    core_pos, hist_pos = all_start_core(fix_pos)
    fix_multi = [("x", "y", "z"), ("y", "z", "w"), ("a", "b", "c")]
    core_m, hist_m = all_start_core(fix_multi)

    preflight = {
        "domain": "formulazioni senza ripetizioni interne di forma",
        "preserved_internal_dup_n": len(preserved_dup),
        "library_thoughts_n": len(library),
        "active_formulations_n": len(sentences),
        "gpt_expected_survivors": 0,
        "survivors": len(core),
        "history": hist,
        "match_gpt_zero": len(core) == 0,
        "plurality_min3": {"survivors": len(core2), "history_tail": hist2[-1]},
        "fixture_positive_triangle": {
            "survivors": len(core_pos),
            "iterations": len(hist_pos),
            "expect_gt0": len(core_pos) > 0,
        },
        "fixture_multi_iter": {
            "survivors": len(core_m),
            "iterations": len(hist_m),
            "history": hist_m,
        },
        "correctness_note": (
            "punto fisso: ogni formulazione superstite usa solo forme che sono inizi; "
            "necessario per all-start sul catalogo finito; non certifica copertura pagine"
        ),
    }
    (OUT / "PREFLIGHT_ALL_START_030REVB.json").write_text(
        json.dumps(preflight, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    prof = profiles_for_catalog(sentences)
    caps = capacity_bounds(100, 60, 25, 1)
    viol = contexts_violating(prof["cont_sets"], caps["alternatives_per_open_context_min"])
    prof["cards"] = annotate_frequency_floors(prof["cards"], 100, 25, 1)
    math_out = {
        "D": prof["D"],
        "L": prof["L"],
        "starts_n": len(prof["starts"]),
        "singletons_n": len(prof["singletons"]),
        "capacity": caps,
        "contexts_violating_n": len(viol),
        "contexts_violating_sample": viol[:30],
        "cards_sample": {k: prof["cards"][k] for k in list(prof["cards"])[:5]},
    }
    (OUT / "MATH_PROFILES_030REVB.json").write_text(
        json.dumps(math_out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    # dump cards jsonl (math)
    (CAND / "MATH_CARDS_030REVB.jsonl").write_text(
        "\n".join(json.dumps(v, ensure_ascii=False) for v in prof["cards"].values()) + "\n",
        encoding="utf-8",
    )

    ling = build_linguistic_cards(prof["forms"])
    (CAND / "LING_CARDS_030REVB.jsonl").write_text(
        "\n".join(json.dumps(v, ensure_ascii=False) for v in ling["cards"].values()) + "\n",
        encoding="utf-8",
    )
    (OUT / "LING_PROFILES_030REVB.json").write_text(
        json.dumps({"n": ling["n"], "NOTE": ling["NOTE"]}, indent=2) + "\n", encoding="utf-8"
    )

    matrix = build_context_matrix(sentences)
    (OUT / "CONTEXT_MATRIX_030REVB.json").write_text(
        json.dumps({
            "matrix_type": matrix["matrix_type"],
            "rows_n": matrix["rows_n"],
            "open_contexts_n": matrix["open_contexts_n"],
            "sample": matrix["rows"][:15],
            "NOTE": matrix["NOTE"],
        }, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    # full matrix separately (may be large)
    (OUT / "CONTEXT_MATRIX_FULL_030REVB.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in matrix["rows"]) + "\n",
        encoding="utf-8",
    )

    diag = diagnose(sentences, 100, 60, 25, 1)
    (OUT / "DIAGNOSIS_030REVB.json").write_text(
        json.dumps(diag, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    inv = propose_candidates(sentences)
    (OUT / "INVERSE_CANDIDATES_030REVB.json").write_text(
        json.dumps(inv, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    # capacity scan densities
    scan = []
    for P in (50, 100, 200):
        for d in (40, 60, 80):
            for r in (20, 25, 30, 40):
                b = capacity_bounds(P, d, r, 1)
                scan.append({
                    **b,
                    "D_catalog": prof["D"],
                    "D_ok": prof["D"] >= b["D_min_necessary"],
                    "all_start_core_empty": len(core) == 0,
                    "page_solver_blocked_by_preflight": len(core) == 0,
                })
    (OUT / "CAPACITY_SCAN_030REVB.json").write_text(
        json.dumps({"scan": scan, "NOTE": "necessarie non sufficienti"}, indent=2) + "\n",
        encoding="utf-8",
    )

    elapsed = round(time.perf_counter() - t0, 4)
    summary = {
        "elapsed_s": elapsed,
        "preflight_survivors": len(core),
        "match_gpt_zero": len(core) == 0,
        "D": prof["D"],
        "starts": len(prof["starts"]),
        "matrix_rows": matrix["rows_n"],
        "LOCK": False,
        "EDITORIALLY_APPROVED": False,
        "P3C_WINDOW_NOT_ADOPTED": True,
        "ALL_START_REQUIREMENT": True,
    }
    (OUT / "RUN_LAB_030REVB.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
