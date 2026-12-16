"""Studi densita: astratto (combinatorio) vs linguistico (forme documentate)."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from architecture.p1_ring_experiment import FAM  # noqa: E402


def abstract_scale(n_pages: int, objects_per_page: int) -> dict:
    """Scalabilita combinatoria astratta: prodotto scelte locali, senza parole IT inventate."""
    # ipotesi: 4 famiglie periodiche, ciascuna pagina ha K oggetti astratti della famiglia
    families = 4
    if n_pages % families != 0:
        return {"error": "n_pages must be multiple of 4"}
    total_occ = n_pages * objects_per_page
    # P1: start page * 2 dirs * (objects_per_page) * (objects_next)^(h-1) se nessuna ripetizione id
    # bound grezzo orizzonte 4 con adiacenza
    h = 4
    # scelta iniziale
    starts = n_pages * 2 * objects_per_page
    # tre passi successivi: al piu objects_per_page ciascuno (upper)
    paths_upper = starts * (objects_per_page ** (h - 1))
    return {
        "n_pages": n_pages,
        "objects_per_page": objects_per_page,
        "total_occurrences": total_occ,
        "horizon": h,
        "paths_upper_bound_P1": paths_upper,
        "invariant": "se ogni pagina ha firma di famiglia periodica ABCD, la prova locale resta indipendente da n_pages",
        "not_italian_words": True,
    }


def linguistic_density() -> dict:
    """Densita ottenibile con famiglie 019 documentate (categorie segregate per pagina)."""
    per_period_pages = 4
    per_period_occ = sum(len(v) for v in FAM.values())
    dens = per_period_occ / per_period_pages
    return {
        "documented_forms": sorted({f for fs in FAM.values() for f in fs}),
        "occ_per_period": per_period_occ,
        "pages_per_period": per_period_pages,
        "density_occ_per_page": dens,
        "mixed_categories_inside_page": False,
        "note": "pagine monofamiglia; non soddisfano ancora il requisito estetico 'apparentemente miste'",
        "gap_to_editorial_guess_20_50": {
            "current": dens,
            "target_band": [20, 50],
            "factor": f"circa {20/dens:.1f}x - {50/dens:.1f}x forme/documentazione aggiuntiva o ripetizioni controllate",
        },
    }


def main() -> int:
    report = {
        "abstract": {
            "100x10": abstract_scale(100, 10),
            "100x20": abstract_scale(100, 20),
            "200x10": abstract_scale(200, 10),
            "200x20": abstract_scale(200, 20),
        },
        "linguistic_019": linguistic_density(),
        "mixed_pages_research": {
            "status": "OPEN",
            "risk": "mescolare famiglie in pagina puo rompere invariante P1 o creare BAD locali P3",
            "requirement_final": "pagine apparentemente miste",
        },
    }
    (ROOT / "results" / "DENSITY_STUDIES_021.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "ling_density": report["linguistic_019"]["density_occ_per_page"],
        "abs_100x10_occ": report["abstract"]["100x10"]["total_occurrences"],
        "mixed": report["mixed_pages_research"]["status"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
