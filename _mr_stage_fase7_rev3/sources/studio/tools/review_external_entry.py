"""Entry point supervisore: revisione misura su JSONL esterno (no hold-out in repo).

Uso:
  python studio/tools/review_external_entry.py --input path.jsonl --out report.json
JSONL: {"id","text"} per riga. Solo misura; non applica.
"""
from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path

from studio.services.library_review import _phrase_snapshot
from studio.services.project_store import temporary_data_dir, save_project


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit", type=int, default=200)
    args = ap.parse_args()
    inp = Path(args.input)
    rows_in = []
    for ln in inp.read_text(encoding="utf-8").splitlines():
        if not ln.strip():
            continue
        obj = json.loads(ln)
        rows_in.append(
            {
                "id": str(obj.get("id") or f"ext_{len(rows_in)}"),
                "text": str(obj.get("text") or ""),
            }
        )
    rows_in = rows_in[: max(1, int(args.limit))]
    td = Path(tempfile.mkdtemp(prefix="tg_rev_ext_"))
    with temporary_data_dir(td):
        save_project(
            {
                "phrases": rows_in,
                "aliases": {},
                "pipeline": {},
                "vocabulary": {},
                "exclusion_registry": [],
            }
        )
        snaps = [_phrase_snapshot(r["id"], r) for r in rows_in]
    by = {}
    for s in snaps:
        by[s["proposal"]] = by.get(s["proposal"], 0) + 1
    out = {
        "ok": True,
        "n": len(snaps),
        "by_proposal": by,
        "rows": snaps,
        "applied": False,
        "note": "sola misura; nessuna scrittura sul project live",
    }
    Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "n": len(snaps), "by_proposal": by}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
