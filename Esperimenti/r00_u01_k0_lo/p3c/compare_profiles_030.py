"""Confronto A/B/C/D: esperimenti, non adozione autoriale."""
from __future__ import annotations

import json
from pathlib import Path

from p3c_core_030 import all_start_feasible, catalog_stats
from exact_cover_cpsat_030 import exact_hitting_set, load_active

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "p3c" / "results"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    sentences = load_active()
    st = catalog_stats(sentences)
    asf = all_start_feasible(st)
    hit = exact_hitting_set(st["cont_sets"], time_limit=60.0)
    # dimensionamento teorema frequenze
    P, dens = 100, 60
    occ = P * dens
    caps = {}
    for r in (20, 25, 30, 40):
        d_min = (occ + r - 1) // r
        caps[str(r)] = {
            "D_min_necessary": d_min,
            "F_min_if_all_starts_and_every_page": d_min * ((P + r - 1) // r),
            "NOTE": "necessarie non sufficienti; non vincoli editoriali approvati",
        }
    # window probe results if present
    win = {}
    wp = OUT / "WINDOW_CONTRACT_030.json"
    if wp.exists():
        win = json.loads(wp.read_text(encoding="utf-8"))
    imp = {}
    ip = OUT / "IMPORT_WINDOW_PROBE_030.json"
    if ip.exists():
        imp = json.loads(ip.read_text(encoding="utf-8"))

    scenarios = {
        "A_P3C_STRICT_ALL_START": {
            "description": "Qualsiasi forma come inizio; ogni pagina compatibile",
            "status": asf["ALL_START_AND_FULL_COVER"],
            "evidence": "ALLSTART_PROOF_030.json",
            "adopted": False,
        },
        "B_P3C_NATURAL_START": {
            "description": "Inizio linguisticamente compatibile; ogni pagina compatibile",
            "status": "OPEN_RESEARCH",
            "M_EXACT_ignore_allstart": hit.get("M_EXACT"),
            "requires_density_at_least_M": hit.get("M_EXACT"),
            "D": st["D"],
            "feasible_if_density_ge_M_and_density_le_D": (
                hit.get("M_EXACT") is not None and hit["M_EXACT"] <= st["D"]
            ),
            "adopted": False,
            "NOTE": "ancora ostacolato da densita prodotto 60 << M se M~267",
        },
        "C_P3C_WINDOW_4": {
            "description": "Inizio compatibile; copertura in 4 pagine contigue",
            "status": "EXPERIMENT",
            "gpt_claim": "100p x60, 97 finestre, 36569 PASS (da ZIP)",
            "import_ok": imp.get("ok"),
            "local_verify": next((r for r in (win.get("runs") or []) if r.get("W") == 4), None),
            "adopted": False,
            "P3C_STRICT": False,
        },
        "D_P3C_WINDOW_5": {
            "description": "Inizio compatibile; copertura in 5 pagine contigue",
            "status": "EXPERIMENT",
            "gpt_claim": "100p x60 balanced, 96 finestre, 36192 PASS (da ZIP)",
            "import_ok": imp.get("ok"),
            "local_verify": next((r for r in (win.get("runs") or []) if r.get("W") == 5), None),
            "adopted": False,
            "P3C_STRICT": False,
        },
    }
    report = {
        "scenarios": scenarios,
        "frequency_theorem": {"P": P, "density": dens, "occurrences": occ, "caps": caps},
        "author_choice_pending": True,
        "LOCK": False,
        "EDITORIALLY_APPROVED": False,
        "best_for_author_idea": (
            "B se riusciamo a far scendere M e aumentare inizi naturali; "
            "C/D per prova matematica a densita 60 con sfoglio limitato; "
            "A impossibile sul catalogo 029"
        ),
    }
    (OUT / "COMPARE_PROFILES_030.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "A": scenarios["A_P3C_STRICT_ALL_START"]["status"],
        "B_M": hit.get("M_EXACT"),
        "C_import": imp.get("ok"),
        "D_import": imp.get("ok"),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
