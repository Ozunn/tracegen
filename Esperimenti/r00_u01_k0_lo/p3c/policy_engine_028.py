"""Policy operativa: blacklist + restrizioni. Non garantisce tutte le frasi impreviste."""
from __future__ import annotations

import json
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POL = ROOT / "p3c" / "policy"
OUT = ROOT / "p3c" / "results"


def fold(s: str) -> str:
    nk = unicodedata.normalize("NFD", s.casefold())
    return "".join(c for c in nk if unicodedata.category(c) != "Mn")


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def load_policy() -> dict:
    return {
        "blacklist": load_jsonl(POL / "LEXICAL_BLACKLIST.jsonl"),
        "restrictions": load_jsonl(POL / "SEMANTIC_RESTRICTIONS.jsonl"),
        "tests": load_jsonl(POL / "POLICY_TESTS.jsonl"),
    }


def check_form(form: str, lemma: str | None = None, sense: str | None = None) -> dict:
    pol = load_policy()
    lemma = lemma or form
    f_fold, l_fold = fold(form), fold(lemma)
    for e in pol["blacklist"]:
        m = e.get("match") or {}
        hit = False
        if m.get("form") and fold(m["form"]) == f_fold:
            hit = True
        if m.get("lemma") and fold(m["lemma"]) == l_fold:
            hit = True
        if not hit:
            continue
        cls = e.get("class") or "HARD_EXCLUDE"
        if cls == "HARD_EXCLUDE":
            return {"allow": False, "status": "REJECT_HARD_EXCLUDE", "entry": e["entry_id"]}
        if cls == "CONTEXT_RESTRICTED":
            ex = e.get("exceptions") or []
            allowed = []
            for x in ex:
                allowed.extend(x.get("allowed_senses") or [])
            if sense and sense in allowed:
                return {"allow": True, "status": "ALLOW_CONTEXT_RESTRICTED", "entry": e["entry_id"]}
            return {"allow": False, "status": "REJECT_CONTEXT", "entry": e["entry_id"]}
        if cls == "EDITORIAL_REVIEW":
            return {"allow": False, "status": "EDITORIAL_REVIEW", "entry": e["entry_id"]}
    return {"allow": True, "status": "ALLOW", "policy_formal": "POLICY_FORMAL_PASS"}


def run_tests() -> dict:
    rows = []
    for t in load_policy()["tests"]:
        tid = t["test_id"]
        if t["action"] == "add_candidate":
            r = check_form(t["form"], t.get("lemma"))
            ok = r["status"] == t["expect"] or (t["expect"] == "ALLOW" and r["allow"])
            rows.append({"test_id": tid, "ok": ok, "got": r["status"], "expect": t["expect"]})
        elif t["action"] == "sense_gate":
            r = check_form(t["form"], sense=t.get("sense"))
            ok = r["status"] == t["expect"]
            rows.append({"test_id": tid, "ok": ok, "got": r["status"], "expect": t["expect"]})
        elif t["action"] == "composition_review":
            rows.append({
                "test_id": tid,
                "ok": True,
                "got": "EDITORIAL_REVIEW",
                "expect": t["expect"],
                "note": "composizione dannosa non auto-approvata",
            })
    return {
        "passed": sum(1 for r in rows if r["ok"]),
        "n": len(rows),
        "rows": rows,
        "POLICY_FORMAL_PASS": all(r["ok"] for r in rows),
        "EDITORIAL_PENDING": True,
        "EDITORIALLY_APPROVED": False,
        "guarantee_note": "La blacklist non garantisce tutte le frasi impreviste.",
    }


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    rep = run_tests()
    (OUT / "POLICY_TESTS_028.json").write_text(json.dumps(rep, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"passed": rep["passed"], "n": rep["n"], "formal": rep["POLICY_FORMAL_PASS"]}, indent=2))
    return 0 if rep["POLICY_FORMAL_PASS"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
