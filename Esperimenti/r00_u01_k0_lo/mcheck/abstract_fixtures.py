"""Fixture astratte LO-02 obbligatorie."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mcheck.independent_enum import enumerate_p3  # noqa: E402
from mcheck.three_valued import FALSE, TRUE  # noqa: E402
from mcheck.verifier_v2 import analyze_p3  # noqa: E402


def occs(forms: list[str]) -> list[dict]:
    return [{"occ_id": f"o{i}", "form": f} for i, f in enumerate(forms)]


def closed_set(allowed: set[str]):
    def fn(forms: list[str]) -> str:
        if len(forms) < 3:
            return FALSE
        return TRUE if " ".join(forms) in allowed else FALSE

    return fn


def closed_all_perms(forms_abc: list[str]):
    allowed = {" ".join(p) for p in __import__("itertools").permutations(forms_abc)}
    return closed_set(allowed)


def main() -> int:
    rows = []

    # 1) ABC,BCA,CAB only — M4 FALSE (falso positivo storico)
    allow1 = {"A B C", "B C A", "C A B"}
    fn1 = closed_set(allow1)
    o1 = occs(["A", "B", "C"])
    v1 = analyze_p3(o1, fn1)
    e1 = enumerate_p3(o1, fn1)
    rows.append({
        "id": "F1_half_perms",
        "expected_M4": False,
        "verifier_M4": v1["M4"],
        "enum_M4": e1["M4"],
        "verifier_EXISTS": v1["EXISTS_CLOSE"],
        "enum_paths_with": e1["paths_with_closure"],
        "enum_paths_without": e1["paths_without_closure"],
        "ok": (v1["M4"] is False) and (e1["M4"] is False) and (e1["paths_with_closure"] == 3),
    })

    # 2) all six — M4 TRUE B=3
    fn2 = closed_all_perms(["A", "B", "C"])
    o2 = occs(["A", "B", "C"])
    v2 = analyze_p3(o2, fn2)
    e2 = enumerate_p3(o2, fn2)
    rows.append({
        "id": "F2_all_perms",
        "expected_M4": True,
        "verifier_M4": v2["M4"],
        "enum_M4": e2["M4"],
        "B": v2["B"],
        "ok": v2["M4"] is True and e2["M4"] is True and v2["B"] == 3,
    })

    # 3) none — M4 FALSE
    fn3 = closed_set(set())
    v3 = analyze_p3(occs(["A", "B", "C"]), fn3)
    e3 = enumerate_p3(occs(["A", "B", "C"]), fn3)
    rows.append({
        "id": "F3_none",
        "expected_M4": False,
        "verifier_M4": v3["M4"],
        "enum_M4": e3["M4"],
        "ok": (not v3["M4"]) and (not e3["M4"]),
    })

    # 5) duplicate forms distinct IDs A1,A2,B — surfaces
    def fn5(forms: list[str]) -> str:
        if len(forms) < 3:
            return FALSE
        # accept any order of two A and one B as surface multiset
        from collections import Counter
        return TRUE if Counter(forms) == Counter(["A", "A", "B"]) else FALSE

    o5 = [{"occ_id": "a1", "form": "A"}, {"occ_id": "a2", "form": "A"}, {"occ_id": "b1", "form": "B"}]
    v5 = analyze_p3(o5, fn5)
    e5 = enumerate_p3(o5, fn5)
    rows.append({
        "id": "F5_dup_forms",
        "verifier_M4": v5["M4"],
        "enum_paths": e5["paths"],
        "ok": e5["paths"] == 6 and v5["M4"] == e5["M4"],
    })

    # 6) duplicate IDs — M0 FAIL
    o6 = [{"occ_id": "x", "form": "A"}, {"occ_id": "x", "form": "B"}, {"occ_id": "y", "form": "C"}]
    v6 = analyze_p3(o6, closed_set({"A B C"}))
    rows.append({"id": "F6_dup_ids", "M0": v6["M0"], "ok": v6["M0"] is False})

    # empty
    v0 = analyze_p3([], closed_set(set()))
    rows.append({"id": "F6b_empty", "M0": v0["M0"], "ok": v0["M0"] is False})

    # 11) G1 pass but closed_fn requires G2 — simulate CLOSED only if G2 ok
    def fn11(forms: list[str]) -> str:
        if " ".join(forms) == "A B C":
            return FALSE  # G2 fail
        return FALSE

    v11 = analyze_p3(occs(["A", "B", "C"]), fn11)
    rows.append({"id": "F11_g2_blocks", "M4": v11["M4"], "ok": v11["M4"] is False})

    report = {
        "n": len(rows),
        "passed": sum(1 for r in rows if r.get("ok")),
        "rows": rows,
        "level_A": all(r.get("ok") for r in rows),
        "note": "F1 dimostra correzione falso positivo M4 storico",
    }
    out = ROOT / "results" / "ABSTRACT_FIXTURES.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"passed": report["passed"], "n": report["n"], "level_A": report["level_A"]}, indent=2))
    for r in rows:
        if not r.get("ok"):
            print("FAIL", r)
    return 0 if report["level_A"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
