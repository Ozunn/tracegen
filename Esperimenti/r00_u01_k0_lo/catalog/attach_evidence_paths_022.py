"""Arricchisce il catalogo con almeno un evidence_path riproducibile (page_id+occ_id)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAT = ROOT / "catalog"
DIV = ROOT / "architecture" / "diverse_books"


def load_jsonl(p: Path) -> list[dict]:
    if not p.exists():
        return []
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def main() -> int:
    thoughts_by_surface: dict[str, dict] = {}
    for d in sorted(DIV.glob("diverse_*")):
        for t in load_jsonl(d / "reachable_thoughts.jsonl"):
            if t.get("evidence_path") and t.get("surface"):
                thoughts_by_surface[t["surface"]] = {**t, "book_id": d.name}
    forms_path = CAT / "FORMULATIONS.jsonl"
    rows = load_jsonl(forms_path)
    n_attach = 0
    out = []
    for r in rows:
        surf = r.get("surface")
        hit = thoughts_by_surface.get(surf)
        if hit and hit.get("evidence_path"):
            r["evidence_path"] = hit["evidence_path"]
            r["evidence_path_exists"] = True
            r["reachable_book_ids"] = sorted(set((r.get("reachable_book_ids") or []) + [hit["book_id"]]))
            n_attach += 1
        else:
            r.setdefault("evidence_path_exists", False)
            r.setdefault("evidence_path", None)
        out.append(r)
    with forms_path.open("w", encoding="utf-8") as fh:
        for r in out:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    concepts = load_jsonl(CAT / "THOUGHT_CATALOG.jsonl")
    by_cid: dict[str, dict] = {}
    for r in out:
        for cid in r.get("concept_ids") or []:
            if r.get("evidence_path"):
                by_cid.setdefault(cid, r)
    c_out = []
    for c in concepts:
        ex = by_cid.get(c.get("concept_id"))
        if ex:
            c["desired_thought"] = c.get("interpretation")
            c["generated_thought"] = ex.get("surface")
            c["example_evidence_path"] = ex.get("evidence_path")
            c["example_interpretation"] = ex.get("semantic_representation")
            c["linguistic_status"] = ex.get("validation_status")
            c["editorial_status"] = ex.get("editorial_status", "PENDING")
            c["reachable_config"] = (ex.get("reachable_book_ids") or [None])[0]
        c_out.append(c)
    with (CAT / "THOUGHT_CATALOG.jsonl").open("w", encoding="utf-8") as fh:
        for c in c_out:
            fh.write(json.dumps(c, ensure_ascii=False) + "\n")
    # sync JSON catalog formulations if present
    jpath = CAT / "THOUGHT_CATALOG.json"
    if jpath.exists():
        blob = json.loads(jpath.read_text(encoding="utf-8"))
        blob["formulations"] = out
        blob["concepts"] = c_out
        blob["version"] = "r00_thought_catalog_022"
        jpath.write_text(json.dumps(blob, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    report = {
        "formulations": len(out),
        "with_evidence_path": n_attach,
        "concepts_enriched": sum(1 for c in c_out if c.get("example_evidence_path")),
        "note": "evidence_path reale; non basta evidence_path_exists=true",
    }
    (ROOT / "results" / "CATALOG_EVIDENCE_022.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
