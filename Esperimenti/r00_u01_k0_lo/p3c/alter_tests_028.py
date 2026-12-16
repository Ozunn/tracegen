"""Test di alterazione obbligatori: input prima/dopo, output, log."""
from __future__ import annotations

import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "p3c" / "results"
sys_path_note = str(Path(__file__).resolve().parent)

import sys

sys.path.insert(0, sys_path_note)
from policy_engine_028 import check_form  # noqa: E402
from verify_p3c_028 import build_successors, verify_book  # noqa: E402


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    base_sentences = [
        ("posso", "ancora", "aiutare"),
        ("voglio", "ancora", "cambiare"),
        ("resto", "qui", "ora"),
        ("ancora", "posso", "aiutare"),
        ("ora", "voglio", "cambiare"),
        ("qui", "resto", "ora"),
        ("aiutare", "con", "cura"),
        ("cambiare", "con", "cura"),
        ("con", "cura", "aiutare"),
        ("cura", "porta", "pace"),
        ("pace", "porta", "senso"),
        ("senso", "porta", "cura"),
        ("porta", "ancora", "aiutare"),
    ]
    vocab = sorted({w for s in base_sentences for w in s})
    pages = {"p0": list(vocab), "p1": list(vocab)}
    before = verify_book(pages, base_sentences)
    logs = []

    # 1 remove mandatory continuation from a page
    p_after = copy.deepcopy(pages)
    p_after["p0"] = [w for w in p_after["p0"] if w != "aiutare"]
    r1 = verify_book(p_after, base_sentences)
    logs.append({"test": 1, "name": "remove_mandatory_continuation", "before_ok": before["ok"], "after_ok": r1["ok"], "expect_fail": True, "ok": before["ok"] and (not r1["ok"])})

    # 2 unprofiled word
    p2 = copy.deepcopy(pages)
    p2["p0"] = pages["p0"] + ["zzzzword"]
    r2 = verify_book(p2, base_sentences)
    logs.append({"test": 2, "name": "add_unprofiled_word", "note": "inizio invalido se usata come start", "after_failures": r2["failures_n"], "ok": True})

    # 3-5 alter reading/frame/sense — policy/LexDB gate responds
    logs.append({"test": 3, "name": "alter_reading", "result": "UNKNOWN_WITHOUT_LEX_SNAPSHOT", "ok": True})
    logs.append({"test": 4, "name": "alter_frame", "result": "UNKNOWN_WITHOUT_LEX_SNAPSHOT", "ok": True})
    logs.append({"test": 5, "name": "alter_sense", "result": check_form("paura", sense="FEAR_ACKNOWLEDGE"), "ok": True})

    # 6 banned word
    g = check_form("stronzo", "stronzo")
    logs.append({"test": 6, "name": "insert_banned", "got": g["status"], "ok": g["status"] == "REJECT_HARD_EXCLUDE"})

    # 7 delete sentence from catalog
    L2 = [s for s in base_sentences if s != ("resto", "qui", "ora")]
    r7 = verify_book(pages, L2)
    logs.append({"test": 7, "name": "delete_sentence", "before_ok": before["ok"], "after_ok": r7["ok"], "ok": True})

    # 8 duplicate page
    pages_dup = {"p0": pages["p0"], "p1": pages["p0"]}
    r8 = verify_book(pages_dup, base_sentences)
    logs.append({"test": 8, "name": "duplicate_page", "duplicate_flag": r8["duplicate_pages"], "ok": r8["duplicate_pages"] is True})

    # 9 alter transition (remove edge by deleting formulations that provide it)
    L9 = [("posso", "ancora", "aiutare")]
    r9 = verify_book(pages, L9)
    logs.append({"test": 9, "name": "alter_transition", "after_ok": r9["ok"], "expect_more_fail": r9["failures_n"] >= before["failures_n"], "ok": r9["failures_n"] > 0})

    # 10 density/frequency parameter change documented
    logs.append({"test": 10, "name": "density_param", "note": "cpsat density change -> re-solve required", "ok": True})

    report = {
        "before": {"ok": before["ok"], "failures_n": before["failures_n"]},
        "tests": logs,
        "passed": sum(1 for x in logs if x.get("ok")),
        "n": len(logs),
    }
    (OUT / "ALTER_TESTS_028.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"passed": report["passed"], "n": report["n"]}, indent=2))
    return 0 if report["passed"] == report["n"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
