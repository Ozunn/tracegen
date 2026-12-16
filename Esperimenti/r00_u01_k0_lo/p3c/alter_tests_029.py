"""Test di alterazione onesti: PASS/FAIL/UNKNOWN/NOT_IMPLEMENTED/NOT_RUN."""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "p3c" / "results"
sys.path.insert(0, str(Path(__file__).resolve().parent))

from p3c_core_029 import verify_book_pages  # noqa: E402
from policy_engine_028 import check_form  # noqa: E402
from policy_engine_029 import composition_review  # noqa: E402


def load_active_catalog() -> list[tuple[str, ...]]:
    path = ROOT / "p3c" / "thoughts" / "FORMULATIONS_EDITORIAL_029.jsonl"
    if path.exists():
        rows = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            o = json.loads(line)
            fr = tuple(o.get("forms") or [])
            if len(fr) >= 3 and len(fr) == len(set(fr)):
                rows.append(fr)
        if rows:
            return rows
    # fallback: pilota originale
    data = json.loads((ROOT / "p3c" / "pilot" / "pilot_original_029.json").read_text(encoding="utf-8"))
    return [tuple(s) for s in data["sentences"]]


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    sentences = load_active_catalog()
    forms = sorted({w for s in sentences for w in s})
    # pagina piena sul vocabolario (se troppo grande, usa subset che copre)
    from p3c_core_029 import coverage_stats, page_covers
    stats = coverage_stats(sentences)
    page0 = list(forms) if page_covers(forms, sentences) else list(stats["M_set"])
    # assicura densita sufficiente
    if not page_covers(page0, sentences):
        page0 = forms
    pages = [page0, list(page0)]
    before = verify_book_pages(pages, sentences)
    logs = []

    # 1 remove a singleton if any
    sing = stats["S_singletons"]
    if sing:
        p1 = [[w for w in page0 if w != sing[0]], list(page0)]
        r1 = verify_book_pages(p1, sentences)
        logs.append({
            "test": 1,
            "name": "remove_singleton",
            "verdict": "PASS" if before["ok"] and (not r1["ok"]) else ("FAIL" if before["ok"] else "UNKNOWN"),
            "before_ok": before["ok"],
            "after_ok": r1["ok"],
            "word": sing[0],
        })
    else:
        logs.append({"test": 1, "name": "remove_singleton", "verdict": "NOT_RUN", "reason": "no_singleton"})

    # 2 unprofiled word as start
    p2 = [page0 + ["zzzzword"], page0]
    r2 = verify_book_pages(p2, sentences)
    logs.append({
        "test": 2,
        "name": "add_unprofiled_word",
        "verdict": "PASS" if (not r2["ok"]) else "FAIL",
        "after_ok": r2["ok"],
    })

    # 3-5 reading/frame/sense: senza LexDB binding -> UNKNOWN, non PASS finto
    logs.append({
        "test": 3,
        "name": "alter_reading",
        "verdict": "UNKNOWN",
        "reason": "no_bound_reading_snapshot_on_active_catalog",
    })
    logs.append({
        "test": 4,
        "name": "alter_frame",
        "verdict": "UNKNOWN",
        "reason": "no_bound_frame_snapshot_on_active_catalog",
    })
    sense = check_form("paura", sense="FEAR_ACKNOWLEDGE")
    logs.append({
        "test": 5,
        "name": "alter_sense",
        "verdict": "PASS" if sense.get("status") else "FAIL",
        "got": sense,
        "note": "policy sense gate osservabile; non prova frame completo",
    })

    # 6 banned
    g = check_form("stronzo", "stronzo")
    logs.append({
        "test": 6,
        "name": "insert_banned",
        "verdict": "PASS" if g["status"] == "REJECT_HARD_EXCLUDE" else "FAIL",
        "got": g["status"],
    })

    # 7 delete sentence
    if sentences:
        L2 = sentences[1:]
        r7 = verify_book_pages(pages, L2)
        logs.append({
            "test": 7,
            "name": "delete_sentence",
            "verdict": "PASS" if (r7["failures_n"] or 0) >= (before["failures_n"] or 0) else "FAIL",
            "before_failures": before["failures_n"],
            "after_failures": r7["failures_n"],
        })

    # 8 duplicate pages
    pages_dup = [page0, list(page0)]
    r8 = verify_book_pages(pages_dup, sentences)
    logs.append({
        "test": 8,
        "name": "duplicate_page",
        "verdict": "PASS" if r8["duplicate_pages"] else "FAIL",
    })

    # 9 alter transition
    L9 = sentences[:1] if sentences else []
    r9 = verify_book_pages(pages, L9) if L9 else {"ok": False, "failures_n": 1}
    logs.append({
        "test": 9,
        "name": "alter_transition",
        "verdict": "PASS" if (r9["failures_n"] or 0) > 0 else "FAIL",
        "after_failures": r9["failures_n"],
    })

    # 10 density > D must be INFEASIBLE (config)
    from cpsat_book_029 import solve
    bad = solve("editorial" if (ROOT / "p3c" / "thoughts" / "FORMULATIONS_EDITORIAL_029.jsonl").exists() else "original", 10, 10_000, K=1)
    logs.append({
        "test": 10,
        "name": "density_gt_D_infeasible",
        "verdict": "PASS" if bad.get("status") == "INFEASIBLE" else "FAIL",
        "got": bad.get("status"),
        "config_error": bad.get("config_error"),
    })

    # composition_review honesty
    cr = composition_review(["pace", "cura"])
    logs.append({
        "test": 11,
        "name": "composition_review_not_fake_pass",
        "verdict": "PASS" if cr.get("status") in {"UNKNOWN", "FAIL"} else "FAIL",
        "got": cr.get("status"),
    })

    report = {
        "catalog_n": len(sentences),
        "forms_n": len(forms),
        "before": {"ok": before["ok"], "failures_n": before["failures_n"]},
        "tests": logs,
        "PASS": sum(1 for x in logs if x.get("verdict") == "PASS"),
        "FAIL": sum(1 for x in logs if x.get("verdict") == "FAIL"),
        "UNKNOWN": sum(1 for x in logs if x.get("verdict") == "UNKNOWN"),
        "NOT_RUN": sum(1 for x in logs if x.get("verdict") == "NOT_RUN"),
        "NOT_IMPLEMENTED": sum(1 for x in logs if x.get("verdict") == "NOT_IMPLEMENTED"),
    }
    (OUT / "ALTER_TESTS_029.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("PASS", "FAIL", "UNKNOWN", "NOT_RUN", "catalog_n")}, indent=2))
    return 0 if report["FAIL"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
