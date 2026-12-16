"""Analisi fattibilita libro: D, M, S vs densita 40/60/80."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
OUT = ROOT / "p3c" / "results"
STUDIO = ROOT / "book_studio" / "bundles"

from cpsat_book_029 import load_catalog, solve, write_bundle  # noqa: E402
from p3c_core_029 import coverage_stats  # noqa: E402


def analyze(source: str) -> dict:
    sentences, src = load_catalog(source)
    st = coverage_stats(sentences)
    D, M, S = st["D"], st["M_min_cover_heuristic"], st["S_n"]
    rows = []
    for dens in (40, 60, 80, M, D):
        if dens is None:
            continue
        dens = int(dens)
        reason = []
        feasible_ineq = True
        if dens < M:
            feasible_ineq = False
            reason.append(f"density {dens} < M={M}")
        if dens > D:
            feasible_ineq = False
            reason.append(f"density {dens} > D={D}")
        unique_layout_only = dens == D
        row = {
            "density": dens,
            "inequality_feasible": feasible_ineq,
            "unique_content_if_dens_eq_D": unique_layout_only,
            "reason": reason,
            "note": "inequality_feasible != existence of 100 distinct pages",
        }
        if feasible_ineq and dens <= 80:
            r = solve(source, 100, dens, K=1)
            row["solver_status"] = r.get("status")
            row["compatible_enumerated"] = r.get("compatible_pages_enumerated")
            row["unique_selected"] = r.get("unique_content_selected")
            row["verify_ok"] = (r.get("verification") or {}).get("ok")
            if r.get("pages"):
                write_bundle(r, f"p3c_{source}_d{dens}", sentences)
        elif dens < M:
            row["solver_status"] = "INFEASIBLE"
            row["missing"] = {
                "need_density_at_least": M,
                "or_reduce_M_via": "piu prefissi con continuazioni condivise (famiglie)",
                "singletons_blocking": st["S_singletons"][:30],
                "S_n": S,
            }
        rows.append(row)
    return {
        "catalog_source": src,
        "L_n": len(sentences),
        "D": D,
        "M": M,
        "S": S,
        "singletons_sample": st["S_singletons"][:40],
        "densities": rows,
        "free_start_requirement": "PRESERVED",
        "filler_forbidden": True,
        "EDITORIALLY_APPROVED": False,
    }


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    editorial = analyze("editorial")
    # bundle catalog-only per Book Studio / motore anche senza sintesi
    sentences, src = load_catalog("editorial")
    STUDIO.mkdir(parents=True, exist_ok=True)
    bundle = {
        "id": "p3c_editorial_catalog_029",
        "title": "Catalogo editoriale 029 (senza sintesi libro)",
        "profile": "P3C_COMPATIBLE_CHOICE",
        "tags": ["p3c", "editorial029", "research029"],
        "pages": [],
        "n_pages": 0,
        "n_occ": 0,
        "active_catalog_L": [list(s) for s in sentences],
        "catalog_source": src,
        "engine": {
            "engine_id": "p3c_catalog",
            "navigation_profile": "P3C_COMPATIBLE_CHOICE",
            "horizon": 8,
            "min_len": 3,
            "catalog_source": src,
        },
        "verification": {
            "scale": {k: editorial[k] for k in ("D", "M", "S")},
            "book_synthesis": "NOT_FEASIBLE_AT_40_60_80",
            "editorial_claim": "NOT_APPROVED",
            "P3_UNIVERSAL": "SUSPENDED",
        },
    }
    (STUDIO / "p3c_editorial_catalog_029.json").write_text(
        json.dumps(bundle, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    report = {"editorial": editorial, "LOCK": False}
    (OUT / "SCALE_ANALYSIS_029.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "D": editorial["D"],
        "M": editorial["M"],
        "S": editorial["S"],
        "d40": editorial["densities"][0]["solver_status"],
        "d60": editorial["densities"][1]["solver_status"],
        "d80": editorial["densities"][2]["solver_status"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
