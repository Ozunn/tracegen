"""Test dati Book Studio — distinzione tipi di test (nessuna falsa automation)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
STUDIO = ROOT / "book_studio"


def main() -> int:
    idx = json.loads((STUDIO / "catalog_index.json").read_text(encoding="utf-8"))
    rows = []
    rows.append({"id": "index_nonempty", "ok": len(idx["configs"]) >= 5, "kind": "STATIC_TEST"})
    p = STUDIO / "bundles" / "architecture_diverse_books_diverse_mono_8.json"
    mono = json.loads(p.read_text(encoding="utf-8")) if p.exists() else None
    rows.append({"id": "mono8_loaded", "ok": mono is not None, "kind": "STATIC_TEST"})
    if mono:
        multisets = [tuple(p.get("multiset") or [o["form"] for o in p["occurrences"]]) for p in mono["pages"]]
        rows.append({"id": "no_duplicate_pages", "ok": len(multisets) == len(set(multisets)), "kind": "STATIC_TEST"})
        within = any(
            len([o["form"] for o in pg["occurrences"]]) != len({o["form"] for o in pg["occurrences"]})
            for pg in mono["pages"]
        )
        rows.append({"id": "no_within_dup", "ok": not within, "kind": "STATIC_TEST"})
        with_path = [t for t in mono.get("thoughts") or [] if t.get("evidence_path")]
        rows.append({"id": "evidence_paths", "ok": len(with_path) > 0, "n": len(with_path), "kind": "STATIC_TEST"})
        closed_n = len(mono.get("closed_surfaces") or [])
        rows.append({"id": "closed_surfaces_fullish", "ok": closed_n >= 48, "n": closed_n, "kind": "ENGINE_PARITY_TEST"})
    # P1: respira qui ora piano deve essere in closed_surfaces
    p1p = STUDIO / "bundles" / "architecture_book_p1_100.json"
    if p1p.exists():
        p1 = json.loads(p1p.read_text(encoding="utf-8"))
        surf = "respira qui ora piano"
        rows.append({
            "id": "p1_contains_len4_closure",
            "ok": surf in (p1.get("closed_surfaces") or []),
            "kind": "ENGINE_PARITY_TEST",
        })
        with_ep = sum(1 for t in p1.get("thoughts") or [] if t.get("evidence_path"))
        rows.append({"id": "p1_evidence_paths", "ok": with_ep > 0, "n": with_ep, "kind": "STATIC_TEST"})
    hist = any("printed_repeat" in (c.get("tags") or []) for c in idx["configs"])
    rows.append({"id": "historical_tagged", "ok": hist, "kind": "STATIC_TEST"})
    html = (STUDIO / "index.html").read_text(encoding="utf-8")
    rows.append({"id": "html_hooks", "ok": "studio.js" in html and "pageL" in html, "kind": "STATIC_TEST"})
    report = {
        "passed": sum(1 for r in rows if r["ok"]),
        "n": len(rows),
        "rows": rows,
        "browser_automation": False,
        "test_kinds_present": sorted({r["kind"] for r in rows}),
        "BROWSER_TEST": "NOT_RUN",
        "DESKTOP_TEST": "see app/tests/test_desktop_023.py",
        "note": "browser_automation non assegnato True senza esecuzione reale",
    }
    (ROOT / "results" / "TEST_BOOK_STUDIO_022.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (ROOT / "results" / "TEST_STUDIO_PARITY_023.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"passed": report["passed"], "n": report["n"], "browser_automation": False}, indent=2))
    for r in rows:
        if not r["ok"]:
            print("FAIL", r)
    return 0 if report["passed"] == report["n"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
