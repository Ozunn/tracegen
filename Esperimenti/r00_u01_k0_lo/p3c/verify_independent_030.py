"""Verificatore indipendente: occorrenze fisiche, non solo multiset."""
from __future__ import annotations

import json
from pathlib import Path

from p3c_core_030 import build_successors, open_prefixes
from window_contract_030 import verify_window_book

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "p3c" / "results"
STUDIO = ROOT / "book_studio" / "bundles"


def physical_pages(bundle: dict) -> list[list[str]]:
    pages = []
    for p in bundle.get("pages") or []:
        occs = p.get("occurrences") or []
        words = [o["form"] for o in occs] if occs else list(p.get("multiset") or p.get("words") or [])
        pages.append(words)
    return pages


def check_bundle(path: Path, W: int | None = None) -> dict:
    b = json.loads(path.read_text(encoding="utf-8"))
    pages = physical_pages(b)
    sentences = [tuple(s) for s in (b.get("active_catalog_L") or [])]
    dens = {len(p) for p in pages} if pages else set()
    ids = [o.get("occ_id") for p in (b.get("pages") or []) for o in (p.get("occurrences") or [])]
    row = {
        "bundle": path.name,
        "n_pages": len(pages),
        "densities": sorted(dens),
        "distinct_layouts": len({tuple(sorted(p)) for p in pages}),
        "unique_occ_ids": len(ids) == len(set(ids)) if ids else None,
        "catalog_n": len(sentences),
        "engine_id": (b.get("engine") or {}).get("engine_id"),
        "horizon": (b.get("engine") or {}).get("horizon"),
        "max_formulation_len": max((len(s) for s in sentences), default=0),
        "P3C_STRICT": False,
        "label": (b.get("verification") or {}).get("label") or b.get("title"),
    }
    if sentences and pages and W:
        vw = verify_window_book(pages, sentences, W, require_valid_starts=True)
        row["window"] = {
            "W": W,
            "WINDOW_COVERAGE": vw.get("WINDOW_COVERAGE"),
            "checks": vw.get("window_prefix_checks"),
            "ok": vw.get("ok"),
        }
        row["verdict"] = "PASS" if vw.get("ok") and row["distinct_layouts"] == len(pages) else "FAIL"
    elif not pages:
        row["verdict"] = "NOT_RUN"
    else:
        # single-page style check light
        nxt, closed = build_successors(sentences) if sentences else ({}, set())
        opens = open_prefixes(nxt, closed) if sentences else []
        row["open_prefixes_n"] = len(opens)
        row["verdict"] = "PASS" if row["distinct_layouts"] == len(pages) and (not ids or row["unique_occ_ids"]) else "FAIL"
    # horizon incoherence
    if row.get("horizon") and row.get("max_formulation_len") and row["max_formulation_len"] > row["horizon"]:
        row["horizon_incoherent"] = True
        row["horizon_fix"] = f"raise horizon to >= {row['max_formulation_len']}"
    return row


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    targets = [
        (STUDIO / "p3c_rebuilt_d40_100distinct.json", None),
        (STUDIO / "p3c_original_pilot_200.json", None),
        (STUDIO / "GPT_WINDOW4_100_D60.json", 4),
        (STUDIO / "GPT_WINDOW5_100_D60.json", 5),
    ]
    rows = [check_bundle(p, W) for p, W in targets if p.exists()]
    # horizon fix note on editorial catalog
    ed = ROOT / "p3c" / "thoughts" / "FORMULATIONS_EDITORIAL_029.jsonl"
    max_len = 0
    long9 = 0
    if ed.exists():
        for line in ed.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            fr = json.loads(line).get("forms") or []
            max_len = max(max_len, len(fr))
            if len(fr) == 9:
                long9 += 1
    report = {
        "results": rows,
        "PASS": sum(1 for r in rows if r.get("verdict") == "PASS"),
        "FAIL": sum(1 for r in rows if r.get("verdict") == "FAIL"),
        "NOT_RUN": sum(1 for r in rows if r.get("verdict") == "NOT_RUN"),
        "editorial_horizon": {
            "max_len": max_len,
            "formulations_len_9": long9,
            "declared_legacy_horizon": 8,
            "fix": "horizon bundle/engine >= max formulation length",
        },
        "EDITORIALLY_APPROVED": False,
    }
    (OUT / "VERIFY_INDEPENDENT_030.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({k: report[k] for k in ("PASS", "FAIL", "NOT_RUN", "editorial_horizon")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
