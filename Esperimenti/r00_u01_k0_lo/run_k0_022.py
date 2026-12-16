"""Runner PROMPT 022 — Book Studio + diversita pagine."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run(mod: str) -> dict:
    p = subprocess.run([sys.executable, str(ROOT / mod)], cwd=str(ROOT), capture_output=True, text=True)
    return {"mod": mod, "rc": p.returncode, "out": (p.stdout or "")[-900:], "err": (p.stderr or "")[-500:]}


def main() -> int:
    steps = [
        "architecture/page_diversity_limits.py",
        "architecture/synthesize_diverse_pages.py",
        "lexobj/integrate_imp_adv_022.py",
        "catalog/build_thought_catalog.py",
        "catalog/attach_evidence_paths_022.py",
        "book_studio/compile_studio_bundle.py",
        "book_studio/build_standalone_html.py",
        "book_studio/test_studio_parity.py",
        "certificate/certifier_v6.py",
    ]
    rows = []
    for s in steps:
        r = run(s)
        rows.append(r)
        print(s, "rc=", r["rc"])
        if r["rc"] != 0:
            print(r["out"])
            print(r["err"])

    lim = json.loads((ROOT / "results" / "PAGE_DIVERSITY_LIMITS_022.json").read_text(encoding="utf-8"))
    div = json.loads((ROOT / "results" / "DIVERSE_PAGES_022.json").read_text(encoding="utf-8"))
    studio = json.loads((ROOT / "results" / "TEST_BOOK_STUDIO_022.json").read_text(encoding="utf-8"))
    lex = json.loads((ROOT / "results" / "LEXDB_IMP_ADV_022.json").read_text(encoding="utf-8"))
    idx = json.loads((ROOT / "book_studio" / "catalog_index.json").read_text(encoding="utf-8"))
    report = {
        "version": "book-studio-022",
        "all_rc0": all(r["rc"] == 0 for r in rows),
        "steps": [{"mod": r["mod"], "rc": r["rc"]} for r in rows],
        "monofamily_max_26": lim["monofamily_max"]["verified"],
        "p1_trap": lim["mixed_p1_trap"]["unrecoverable_within_H4"],
        "diverse_configs": [x["id"] for x in div["diverse_books"]],
        "studio_configs": [c["id"] for c in idx["configs"]],
        "studio_tests": studio,
        "lexdb_imp_adv": lex,
        "browser_automation": False,
        "LOCK": False,
        "K1_official": False,
        "CLAIM": "ARCHITECTURE_RESEARCH_PARTIAL",
        "BOOK_STUDIO": "RESEARCH_VIEWER_READY",
    }
    (ROOT / "results" / "RUN_K0_022.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("all_rc0", "CLAIM", "BOOK_STUDIO", "monofamily_max_26", "p1_trap", "LOCK")}, indent=2))
    return 0 if report["all_rc0"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
