"""Verificatore indipendente: copertura + requisiti strutturali editoriali."""
from __future__ import annotations

import json
from pathlib import Path

from p3c_core_029 import verify_book_pages

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "p3c" / "results"
STUDIO = ROOT / "book_studio" / "bundles"


def load_L_from_bundle(b: dict) -> list[tuple[str, ...]]:
    return [tuple(s) for s in (b.get("active_catalog_L") or [])]


def check_bundle(path: Path) -> dict:
    b = json.loads(path.read_text(encoding="utf-8"))
    pages = []
    for p in b.get("pages") or []:
        words = p.get("multiset") or [o["form"] for o in p.get("occurrences") or []]
        pages.append(words)
    sentences = load_L_from_bundle(b)
    if not pages:
        return {
            "bundle": path.name,
            "verdict": "NOT_RUN",
            "reason": "no_pages",
            "catalog_n": len(sentences),
            "engine": (b.get("engine") or {}).get("engine_id"),
            "catalog_source": b.get("catalog_source") or (b.get("engine") or {}).get("catalog_source"),
        }
    if not sentences:
        return {"bundle": path.name, "verdict": "FAIL", "reason": "missing_catalog"}
    ver = verify_book_pages(pages, sentences)
    structural = {
        "exact_density": len({len(p) for p in pages}) == 1,
        "density": len(pages[0]) if pages else None,
        "no_internal_dups": all(len(p) == len(set(p)) for p in pages),
        "distinct_contents": len({tuple(sorted(p)) for p in pages}) == len(pages),
        "engine_is_p3c_catalog": (b.get("engine") or {}).get("engine_id") == "p3c_catalog",
    }
    ok = ver["ok"] and all(structural.values())
    return {
        "bundle": path.name,
        "verdict": "PASS" if ok else "FAIL",
        "verification": ver,
        "structural": structural,
        "catalog_source": b.get("catalog_source") or (b.get("engine") or {}).get("catalog_source"),
    }


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    targets = [
        STUDIO / "p3c_original_pilot_200.json",
        STUDIO / "p3c_rebuilt_d40_100distinct.json",
        STUDIO / "p3c_editorial_catalog_029.json",
    ]
    rows = [check_bundle(p) for p in targets if p.exists()]
    report = {
        "results": rows,
        "PASS": sum(1 for r in rows if r["verdict"] == "PASS"),
        "FAIL": sum(1 for r in rows if r["verdict"] == "FAIL"),
        "NOT_RUN": sum(1 for r in rows if r["verdict"] == "NOT_RUN"),
        "EDITORIALLY_APPROVED": False,
    }
    (OUT / "VERIFY_INDEPENDENT_029.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({k: report[k] for k in ("PASS", "FAIL", "NOT_RUN")}, indent=2))
    return 0 if report["FAIL"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
