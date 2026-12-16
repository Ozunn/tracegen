"""Entry point supervisore: sanify su JSONL esterno senza hold-out in repo.

Uso:
  python studio/tools/sanify_external_entry.py --input path.jsonl --out report.json
JSONL: {"id","text"} per riga. Non richiede etichette.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from studio.services.sanify_service import propose_sanify


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    inp = Path(args.input)
    rows = []
    for ln in inp.read_text(encoding="utf-8").splitlines():
        if not ln.strip():
            continue
        obj = json.loads(ln)
        rows.append(propose_sanify(str(obj.get("text") or ""), unit_id=str(obj.get("id") or "")))
    by = {}
    for r in rows:
        by[r["action"]] = by.get(r["action"], 0) + 1
    out = {"n": len(rows), "by_action": by, "rows": rows}
    Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "n": len(rows), "by_action": by}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
