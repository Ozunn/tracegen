"""MICRO_BOOK_SCALE_PROBE: stesso nucleo N=4 verificato + richiamo catalogo/capacita."""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main() -> int:
    src = ROOT / "MICRO_BOOK_EXPANSION_PROBE.html"
    if not src.exists():
        from book.build_micro_book_expansion import main as build_exp
        build_exp()
    scale = json.loads((ROOT / "results" / "BOOK_SCALE_FEASIBILITY.json").read_text(encoding="utf-8"))
    cat = json.loads((ROOT / "results" / "THOUGHT_CATALOG_SUMMARY.json").read_text(encoding="utf-8"))
    html = src.read_text(encoding="utf-8")
    banner = (
        "<div style='padding:.7rem 1.5rem;background:#2a332c;color:#e8eee8;font-family:Consolas,monospace;font-size:.85rem'>"
        "SCALE PROBE · NON e il libro da 100-200 pagine · capacita frozen N_max="
        f"{scale['current_language']['max_N_with_M4_TRUE']} · "
        f"catalogo concetti={cat.get('concepts_n')} formulazioni={cat.get('formulations_n')} · "
        "gap_100p×10/occ="
        f"{scale['distance_summary']['min_book_occ_at_10pp'] - scale['current_language']['max_N_with_M4_TRUE']}"
        "</div>"
    )
    html = html.replace("<header>", banner + "<header>", 1)
    html = html.replace("MICRO_BOOK EXPANSION PROBE", "MICRO_BOOK SCALE PROBE", 1)
    out = ROOT / "MICRO_BOOK_SCALE_PROBE.html"
    out.write_text(html, encoding="utf-8")
    # export experimental manifest for the verified N=4 only
    cfg = json.loads((ROOT / "expansion" / "config_best_n4.json").read_text(encoding="utf-8"))
    man = {
        "kind": "EXPERIMENTAL_SIMULATION_NOT_FULL_BOOK",
        "config_id": cfg["config_id"],
        "pages": len(cfg["pages"]),
        "occurrences": sum(len(p["occurrences"]) for p in cfg["pages"]),
        "certificate": "NOT_PRODUCT_BOOK",
        "scale_gap_documented": True,
    }
    (ROOT / "book" / "BOOK_MANIFEST.json").write_text(json.dumps(man, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"html": out.name, "manifest": man}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
