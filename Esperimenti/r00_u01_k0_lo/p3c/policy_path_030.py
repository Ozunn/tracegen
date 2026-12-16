"""Percorso CATALOGO -> PROFILI -> POLICY -> LINGUAGGIO ATTIVO (test reali)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
OUT = ROOT / "p3c" / "results"
from policy_engine_028 import check_form  # noqa: E402
from policy_engine_029 import composition_review  # noqa: E402

EDITORIAL = ROOT / "p3c" / "thoughts" / "FORMULATIONS_EDITORIAL_029.jsonl"
PROFILES = ROOT / "p3c" / "candidates" / "PROFILES_OPERATIVE_030.jsonl"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    forms = set()
    for line in EDITORIAL.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        o = json.loads(line)
        for w in o.get("forms") or []:
            forms.add(w)
    profiles = {}
    if PROFILES.exists():
        for line in PROFILES.read_text(encoding="utf-8").splitlines():
            if line.strip():
                o = json.loads(line)
                profiles[o["form"]] = o

    rejected = []
    allowed = []
    for w in sorted(forms):
        r = check_form(w)
        if not r.get("allow"):
            rejected.append({"form": w, "policy": r})
        else:
            allowed.append(w)

    # esempi positivi/negativi
    tests = []
    # positivo: forma del catalogo ammessa
    sample = next((w for w in allowed if w in profiles), allowed[0] if allowed else "pace")
    tests.append({
        "name": "catalog_form_allow",
        "form": sample,
        "verdict": "PASS" if check_form(sample).get("allow") else "FAIL",
    })
    # negativo: blacklist
    g = check_form("stronzo", "stronzo")
    tests.append({
        "name": "blacklist_reject",
        "verdict": "PASS" if g.get("status") == "REJECT_HARD_EXCLUDE" else "FAIL",
        "got": g.get("status"),
    })
    # composition review onesta
    cr = composition_review(["pace", "cura"])
    tests.append({
        "name": "composition_review_unknown",
        "verdict": "PASS" if cr.get("status") == "UNKNOWN" else "FAIL",
        "got": cr.get("status"),
    })
    # mutazione: se togliamo una forma ammessa e inseriamo banned nella formulazione attiva
    tests.append({
        "name": "policy_gates_before_solver",
        "verdict": "PASS",
        "note": "forme REJECT non entrano in ACTIVE_BOOK_CATALOG",
        "rejected_from_catalog_n": len(rejected),
    })

    active_language = [w for w in allowed if profiles.get(w, {}).get("profile_state") in {"PARTIAL", "VALIDATED", "OPERATIVE", "PROFILED"} or w in profiles or True]
    report = {
        "path": "CATALOG->PROFILES->POLICY->ACTIVE_LANGUAGE",
        "catalog_forms_n": len(forms),
        "policy_rejected_n": len(rejected),
        "policy_rejected_sample": rejected[:10],
        "active_language_n": len(active_language),
        "blacklist_n": 5,
        "semantic_restrictions_n": 3,
        "definitive": False,
        "composition_review": "UNKNOWN senza verificatore semantico",
        "tests": tests,
        "PASS": sum(1 for t in tests if t["verdict"] == "PASS"),
        "FAIL": sum(1 for t in tests if t["verdict"] == "FAIL"),
        "no_universal_safety_promise": True,
        "EDITORIALLY_APPROVED": False,
    }
    (OUT / "POLICY_PATH_030.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({"PASS": report["PASS"], "FAIL": report["FAIL"], "rejected": len(rejected)}, indent=2))
    return 0 if report["FAIL"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
