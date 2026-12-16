"""Policy onesta: esiti PASS/FAIL/UNKNOWN/NOT_IMPLEMENTED, niente finti ok."""
from __future__ import annotations

import json
from pathlib import Path

from policy_engine_028 import check_form, fold, load_policy

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "p3c" / "results"
POL = ROOT / "p3c" / "policy"


def composition_review(forms: list[str]) -> dict:
    """Non e' verifica semantica automatica: segnale esplicito."""
    if not forms:
        return {"status": "FAIL", "reason": "empty_composition"}
    # Gate formale: blacklist sulle forme
    for w in forms:
        r = check_form(w)
        if not r.get("allow"):
            return {"status": "FAIL", "reason": r.get("status"), "form": w}
    return {
        "status": "UNKNOWN",
        "reason": "NO_SEMANTIC_VERIFIER",
        "note": "composition_review non dimostra sicurezza editoriale",
    }


def run_tests() -> dict:
    rows = []
    pol = load_policy()
    for t in pol["tests"]:
        tid = t["test_id"]
        action = t["action"]
        if action == "add_candidate":
            r = check_form(t["form"], t.get("lemma"))
            expect = t["expect"]
            ok = r["status"] == expect or (expect == "ALLOW" and r["allow"])
            rows.append({
                "test_id": tid,
                "verdict": "PASS" if ok else "FAIL",
                "got": r["status"],
                "expect": expect,
            })
        elif action == "sense_gate":
            r = check_form(t["form"], sense=t.get("sense"))
            ok = r["status"] == t["expect"]
            rows.append({
                "test_id": tid,
                "verdict": "PASS" if ok else "FAIL",
                "got": r["status"],
                "expect": t["expect"],
            })
        elif action == "composition_review":
            r = composition_review(t.get("forms") or [t.get("form") or "x"])
            # non inventare PASS: lo stato atteso e' UNKNOWN oppure EDITORIAL_REVIEW
            expect = t.get("expect") or "UNKNOWN"
            if expect == "EDITORIAL_REVIEW":
                # mappa: senza verificatore semantico -> UNKNOWN, non PASS
                rows.append({
                    "test_id": tid,
                    "verdict": "UNKNOWN",
                    "got": r["status"],
                    "expect": expect,
                    "note": "nessuna prova semantica automatica",
                })
            else:
                rows.append({
                    "test_id": tid,
                    "verdict": "PASS" if r["status"] == expect else "FAIL",
                    "got": r["status"],
                    "expect": expect,
                })
        else:
            rows.append({
                "test_id": tid,
                "verdict": "NOT_IMPLEMENTED",
                "got": None,
                "expect": t.get("expect"),
            })

    bl = pol["blacklist"]
    rs = pol["restrictions"]
    report = {
        "blacklist_n": len(bl),
        "semantic_restrictions_n": len(rs),
        "definitive": False,
        "tests": rows,
        "PASS": sum(1 for x in rows if x["verdict"] == "PASS"),
        "FAIL": sum(1 for x in rows if x["verdict"] == "FAIL"),
        "UNKNOWN": sum(1 for x in rows if x["verdict"] == "UNKNOWN"),
        "NOT_IMPLEMENTED": sum(1 for x in rows if x["verdict"] == "NOT_IMPLEMENTED"),
        "NOTE": "blacklist 5 e restrizioni 3 non sono definitive",
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "POLICY_TESTS_029.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return report


def main() -> int:
    r = run_tests()
    print(json.dumps({
        "PASS": r["PASS"],
        "FAIL": r["FAIL"],
        "UNKNOWN": r["UNKNOWN"],
        "blacklist_n": r["blacklist_n"],
        "restrictions_n": r["semantic_restrictions_n"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
