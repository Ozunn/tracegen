"""Aggiunge evidence_path concreti ai pensieri P1 100/200 (page_id+occ_id)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def build_index(occs: list[dict]) -> dict[str, list[dict]]:
    by = {}
    for o in occs:
        by.setdefault(o["form"], []).append(o)
    return by


def path_for(surface: str, by_form: dict[str, list[dict]]) -> list[dict] | None:
    used = set()
    path = []
    for f in surface.split():
        cand = next((o for o in by_form.get(f, []) if o["occ_id"] not in used), None)
        if not cand:
            return None
        used.add(cand["occ_id"])
        path.append({"page_id": cand["page_id"], "occ_id": cand["occ_id"], "form": f})
    return path


def patch_book(rel: str) -> dict:
    d = ROOT / rel
    occs = load_jsonl(d / "occurrences.jsonl")
    by = build_index(occs)
    thoughts = load_jsonl(d / "reachable_thoughts.jsonl")
    n = 0
    out = []
    for t in thoughts:
        if not t.get("evidence_path"):
            p = path_for(t.get("surface") or "", by)
            if p:
                t["evidence_path"] = p
                t["evidence_path_exists"] = True
                n += 1
        out.append(t)
    with (d / "reachable_thoughts.jsonl").open("w", encoding="utf-8") as fh:
        for t in out:
            fh.write(json.dumps(t, ensure_ascii=False) + "\n")
    return {"book": rel, "thoughts": len(out), "paths_added": n}


def main() -> int:
    reports = [patch_book("architecture/book_p1_100"), patch_book("architecture/book_p1_200")]
    (ROOT / "results" / "P1_EVIDENCE_PATHS_023.json").write_text(json.dumps(reports, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(reports, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
