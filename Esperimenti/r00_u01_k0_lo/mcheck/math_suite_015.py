"""Suite matematica PROMPT 015: 64 linguaggi, N=4, UNKNOWN."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mcheck.independent_enum_v2 import enumerate_p3  # noqa: E402
from mcheck.three_valued import FALSE, TRUE, UNKNOWN  # noqa: E402
from mcheck.verifier_v3 import analyze_p3  # noqa: E402


def occs(forms: list[str]) -> list[dict]:
    return [{"occ_id": f"o{i}", "form": f} for i, f in enumerate(forms)]


def main() -> int:
    rows = []

    # GPT counterexample: UNKNOWN at len==2, FALSE otherwise → must be M4_UNKNOWN
    def closed_u2(forms: list[str]) -> str:
        return UNKNOWN if len(forms) == 2 else FALSE

    v = analyze_p3(occs(["A", "B", "C"]), closed_u2)
    e = enumerate_p3(occs(["A", "B", "C"]), closed_u2)
    rows.append({
        "id": "UNK_len2",
        "verifier": v["M4_status"],
        "enum": e["M4_status"],
        "ok": v["M4_status"] == "M4_UNKNOWN" and e["M4_status"] == "M4_UNKNOWN"
        and v["verification_status"] == "UNKNOWN",
    })

    # UNKNOWN at depth 3, FALSE later, N=4
    def closed_u3(forms: list[str]) -> str:
        if len(forms) == 3:
            return UNKNOWN
        return FALSE

    v4 = analyze_p3(occs(["A", "B", "C", "D"]), closed_u3)
    e4 = enumerate_p3(occs(["A", "B", "C", "D"]), closed_u3)
    rows.append({
        "id": "UNK_len3_N4",
        "verifier": v4["M4_status"],
        "enum": e4["M4_status"],
        "ok": v4["M4_status"] == "M4_UNKNOWN" and e4["M4_status"] == "M4_UNKNOWN",
    })

    # 64 binary languages on 6 perms of ABC
    perms = [" ".join(p) for p in itertools.permutations(["A", "B", "C"])]
    assert len(perms) == 6
    agree = 0
    for mask in range(64):
        allowed = {perms[i] for i in range(6) if mask & (1 << i)}

        def fn(forms, allowed=allowed):
            if len(forms) < 3:
                return FALSE
            return TRUE if " ".join(forms) in allowed else FALSE

        o = occs(["A", "B", "C"])
        vv = analyze_p3(o, fn)
        ee = enumerate_p3(o, fn)
        if vv["M4_status"] == ee["M4_status"]:
            agree += 1
        else:
            rows.append({"id": f"bin_{mask}", "ok": False, "v": vv["M4_status"], "e": ee["M4_status"]})
    rows.append({"id": "binary_64", "agree": agree, "ok": agree == 64})

    # N=4 variable depth closures: sample 256 masks on first 8 of 24 perms? GPT said 256 experiments
    # We do: for each of 16 choices of which len3 closures + 16 of len4 among a reduced set
    # Simpler faithful: 256 = 2^8 over 8 selected complete perms as possible closures at len 3 or 4
    base4 = ["A", "B", "C", "D"]
    # take 4 len3 prefixes patterns via choosing 3-subsets... use 8 fixed closure strings
    candidates = [
        "A B C", "A B D", "A C D", "B C D",
        "A B C D", "A B D C", "A C B D", "B A C D",
    ]
    agree4 = 0
    for mask in range(256):
        allowed = {candidates[i] for i in range(8) if mask & (1 << i)}

        def fn4(forms, allowed=allowed):
            s = " ".join(forms)
            if s in allowed:
                return TRUE
            return FALSE

        o = occs(base4)
        vv = analyze_p3(o, fn4)
        ee = enumerate_p3(o, fn4)
        if vv["M4_status"] == ee["M4_status"]:
            agree4 += 1
    rows.append({"id": "n4_256", "agree": agree4, "ok": agree4 == 256})

    # historical F1 still FALSE
    allow1 = {"A B C", "B C A", "C A B"}

    def fn1(forms):
        if len(forms) < 3:
            return FALSE
        return TRUE if " ".join(forms) in allow1 else FALSE

    v1 = analyze_p3(occs(["A", "B", "C"]), fn1)
    rows.append({"id": "F1_half", "ok": v1["M4_status"] == "M4_FALSE"})

    # UNKNOWN current + all children TRUE → M4_TRUE
    def closed_unk_then_ok(forms: list[str]) -> str:
        if len(forms) == 2:
            return UNKNOWN
        if len(forms) == 3:
            return TRUE
        return FALSE

    vu = analyze_p3(occs(["A", "B", "C"]), closed_unk_then_ok)
    rows.append({"id": "UNK_then_all_close", "status": vu["M4_status"], "ok": vu["M4_status"] == "M4_TRUE"})

    report = {"passed": sum(1 for r in rows if r.get("ok")), "n": len(rows), "rows": rows}
    report["level_A_math"] = all(r.get("ok") for r in rows)
    (ROOT / "results" / "MATH_SUITE_015.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"passed": report["passed"], "n": report["n"], "level_A_math": report["level_A_math"]}, indent=2))
    for r in rows:
        if not r.get("ok"):
            print("FAIL", r)
    return 0 if report["level_A_math"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
