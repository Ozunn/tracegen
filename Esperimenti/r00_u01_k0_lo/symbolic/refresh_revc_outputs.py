"""Aggiorna verify/NEG/summary REV.C senza alterare CURRENT_BOOK."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from symbolic import family_spec as FS
from symbolic.combinatorics import cartesian
from symbolic.negative_fixtures import run_all_negatives
from symbolic.verify_trace import verify_trace

OUT = ROOT / "symbolic" / "out"
CURRENT = ROOT / "book_studio" / "bundles" / "CURRENT_BOOK.json"


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest().upper()


def main() -> dict:
    before = _sha(CURRENT)
    product = list(cartesian([FS.LEXICA[s] for s in FS.SYMBOLS]))
    machine = [verify_trace(list(t), list(FS.SYMBOLS)) for t in product]
    n_pass = sum(1 for r in machine if r["overall_machine"] == "PASS_MACHINE")
    (OUT / "VERIFY_81_MACHINE.json").write_text(
        json.dumps({"rows": machine, "n": len(machine), "gate": "S00_REVC"}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    # preserva annotazioni umane
    ed_path = OUT / "TRACES_81_EDITORIAL.jsonl"
    prev = {}
    if ed_path.is_file():
        for line in ed_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                prev[row.get("surface") or ""] = row
    lines = []
    for i, row in enumerate(machine, 1):
        old = prev.get(row["surface"]) or {}
        lines.append(
            json.dumps(
                {
                    "trace_id": old.get("trace_id") or f"t{i:03d}",
                    "surface": row["surface"],
                    "words": row["words"],
                    "overall_machine": row["overall_machine"],
                    "S_human": old.get("S_human") or "UNKNOWN",
                    "S_ai_assisted": old.get("S_ai_assisted"),
                    "notes": old.get("notes") or "",
                },
                ensure_ascii=False,
            )
        )
    ed_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    neg = run_all_negatives()
    (OUT / "NEGATIVES_S00.json").write_text(
        json.dumps(neg, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    summary_path = OUT / "RUN_S00_SUMMARY.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.is_file() else {}
    summary.update(
        {
            "machine_pass_n": n_pass,
            "negatives_all_detected": neg.get("all_detected"),
            "negatives_n": neg.get("n"),
            "gate": "S00_REVC",
            "CERTIFIED": False,
            "R00": "PARTIAL",
            "LOCK": False,
            "S01": False,
            "current_sha256_before_revc_refresh": before,
            "current_sha256_after_revc_refresh": _sha(CURRENT),
            "current_unchanged": before == _sha(CURRENT),
        }
    )
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    after = _sha(CURRENT)
    report = {
        "machine_pass_n": n_pass,
        "machine_total": len(machine),
        "negatives_all_detected": neg.get("all_detected"),
        "current_before": before,
        "current_after": after,
        "current_unchanged": before == after,
    }
    (OUT / "REVC_REFRESH.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if before != after:
        raise SystemExit("CURRENT modificato — abort")
    return report


if __name__ == "__main__":
    main()
