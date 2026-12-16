"""Orchestrazione S00 / REV.B: libro, verify, NEG, PDF, catalog, 1296."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from symbolic import family_spec as FS
from symbolic.build_book import build_bundle, build_pages, write_outputs
from symbolic.make_pdf import write_pdf
from symbolic.morph_fixture import build_min_fixture
from symbolic.negative_fixtures import run_all_negatives
from symbolic.pdf_verify import render_and_extract
from symbolic.physical_paths import audit_all_physical

OUT = ROOT / "symbolic" / "out"
STUDIO = ROOT / "book_studio"


def update_catalog() -> None:
    cat = {
        "version": "single_active_book_032_s00_revb",
        "policy": "SINGLE_ACTIVE_BOOK",
        "default_id": "CURRENT",
        "configs": [
            {
                "id": "CURRENT",
                "title": "Micro-oracolo simbolico S00 · 12 pagine (CANDIDATE)",
                "short": "Oracolo simbolico S00",
                "profile": "SYMBOLIC_PATH",
                "tags": ["symbolic", "s00", "current", "revb"],
                "bundle": "bundles/CURRENT_BOOK.json",
                "n_pages": 12,
                "n_occ": 24,
                "words_per_page": 2,
                "user_label": (
                    "Micro-gate S00 REV.B. Compatibilita' integrale candidate. "
                    "Non certificato. Target 100x60 non dimostrato."
                ),
                "certified": False,
                "editorial_status": "EDITORIAL_PENDING",
                "family_id": FS.FAMILY_ID,
            }
        ],
        "archive_note": (
            "CURRENT precedente (P3C) archiviato in book_studio/archive/. "
            "All-start/P3C misto: storici in Evergreen/archive_contracts/."
        ),
    }
    (STUDIO / "catalog_index.json").write_text(
        json.dumps(cat, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def main() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    morph_man = build_min_fixture()
    built = build_pages(FS.SEED)
    phys = audit_all_physical(built["pages"])
    bundle, machine, pre = build_bundle(built)
    paths = write_outputs(bundle, machine, pre)
    neg = run_all_negatives()
    (OUT / "NEGATIVES_S00.json").write_text(
        json.dumps(neg, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (OUT / "PHYSICAL_PATHS_1296.json").write_text(
        json.dumps(phys, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    pdf = write_pdf()
    pdf_info = render_and_extract(pdf, bundle)
    update_catalog()
    summary = {
        "family_id": FS.FAMILY_ID,
        "status": FS.STATUS,
        "seed": FS.SEED,
        "n_pages": len(bundle["pages"]),
        "n_occ": bundle["manifest"]["metrics"]["n_occ"],
        "product_n": bundle["manifest"]["metrics"]["product_n"],
        "machine_pass_n": bundle["verification"]["machine_pass_n"],
        "preflight_pass": pre.get("preflight_pass"),
        "negatives_all_detected": neg.get("all_detected"),
        "physical_paths_n": phys.get("n_paths"),
        "physical_all_closed": phys.get("all_closed"),
        "pdf": str(pdf),
        "pdf_audit": pdf_info,
        "morph_fixture": morph_man,
        "paths": paths,
        "CERTIFIED": False,
        "R00": "PARTIAL",
        "gate": "S00_REVB",
        "LOCK": False,
        "S01": False,
    }
    (OUT / "RUN_S00_SUMMARY.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    res = ROOT / "p3c" / "results"
    res.mkdir(parents=True, exist_ok=True)
    (res / "RUN_S00_SUMMARY.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return summary


if __name__ == "__main__":
    main()
