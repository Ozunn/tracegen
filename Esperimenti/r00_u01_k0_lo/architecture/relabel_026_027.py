"""Rietichetta bundle 026: niente 'Fattibile' globale; metriche e BOOK_M4 reali."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mcheck.book_global_m4 import load_bundle, verify_book  # noqa: E402

STUDIO = ROOT / "book_studio"
BUNDLES = STUDIO / "bundles"
OUT = ROOT / "results"


def relabel(path: Path) -> dict:
    b = load_bundle(path)
    ver = verify_book(b)
    met = ver["metrics"]
    old_title = b.get("title") or path.stem
    new_title = old_title.replace("Fattibile", "Candidato blocchi SAT")
    if "Candidato" not in new_title and "Fattibile" not in old_title:
        new_title = f"Candidato 026 (NON M4 globale) — {met['n_pages']} pagine"
    b["title"] = new_title
    tags = list(b.get("tags") or [])
    for t in ("feasible026",):
        if t in tags:
            tags.remove(t)
    for t in ("block_sat_only", "book_m4_false", "research027"):
        if t not in tags:
            tags.append(t)
    b["tags"] = tags
    eng = dict(b.get("engine") or {})
    # linguaggio ammette len7: allinea horizon analitico
    eng["horizon"] = 7
    eng["horizon_note"] = "allineato a max chiusura len7 MODEL_025; era 6 nei bundle 026"
    eng["evidence_reference"] = "results/BOOK_GLOBAL_M4_027.json"
    b["engine"] = eng
    b["verification"] = {
        "PAGE_DIVERSITY_PASS": met["PAGE_LOCAL_PROPERTY"]["all_pages_distinct"],
        "P3_BLOCK_SAT_PASS": ver.get("P3_BLOCK_SAT_PASS"),
        "P3_BOOK_M4_TRUE": False,
        "BOOK_M4_GLOBAL": ver["BOOK_M4_GLOBAL"],
        "BOOK_M4_WITHIN_H": ver["BOOK_M4_WITHIN_H"],
        "distinct_forms": met["distinct_forms"],
        "n_occ": met["n_occ"],
        "copies_excess_first": met["copies_excess_first"],
        "density_mean": met["density_mean"],
        "gpt_counterexamples": [
            {
                "id": c["id"],
                "forms": c["forms"],
                "occs": c["occs"],
                "fails_recovery": c["fails_recovery"],
            }
            for c in ver["gpt_counterexamples"]
        ],
        "composition_error": ver["composition_error"],
        "linguistic_claim": "MODEL_025_PARTIAL — NOT G0_G3",
        "editorial_claim": "NOT_APPROVED",
        "product_target": "100-200 NOT demonstrated under P3 global M4",
    }
    b["limits"] = [
        "BOOK_M4_GLOBAL FALSE",
        "P3_BLOCK_SAT_PASS != P3_BOOK_M4_TRUE",
        "EDITORIAL PENDING",
        "NON LOCK",
        "ricerca R00 / Prompt 027",
    ]
    path.write_text(json.dumps(b, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"path": str(path), "title": new_title, "BOOK_M4_GLOBAL": ver["BOOK_M4_GLOBAL"], "metrics": met}


def update_catalog(rows: list[dict]) -> None:
    idx_path = STUDIO / "catalog_index.json"
    if not idx_path.exists():
        return
    idx = json.loads(idx_path.read_text(encoding="utf-8"))
    configs = idx.get("configs") or []
    by_id = {c.get("id"): c for c in configs}
    for r in rows:
        bid = Path(r["path"]).stem
        c = by_id.get(bid) or {"id": bid, "bundle": f"bundles/{bid}.json", "profile": "P3_STUDY"}
        c["title"] = r["title"]
        c["tags"] = ["block_sat_only", "book_m4_false", "research027", "expand025"]
        c["n_pages"] = r["metrics"]["n_pages"]
        c["n_occ"] = r["metrics"]["n_occ"]
        c["claim"] = "BLOCK_SAT_ONLY_NOT_BOOK_M4"
        by_id[bid] = c
    idx["configs"] = list(by_id.values())
    idx_path.write_text(json.dumps(idx, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> int:
    rows = []
    for name in ("feasible_026_book100.json", "feasible_026_book200.json"):
        p = BUNDLES / name
        if p.exists():
            rows.append(relabel(p))
    update_catalog(rows)
    OUT.mkdir(exist_ok=True)
    (OUT / "RELABEL_026_027.json").write_text(
        json.dumps({"rows": rows, "LOCK": False}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"relabeled": len(rows), "ids": [Path(r["path"]).stem for r in rows]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
