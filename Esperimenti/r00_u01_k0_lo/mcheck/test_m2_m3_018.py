"""Fixture GPT per M2/M3/EXISTS/B_kind."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mcheck.analyze_k03 import analyze_config, m2_targets, m3_recoverability  # noqa: E402
from mcheck.independent_enum_v2 import enumerate_p3  # noqa: E402
from mcheck.three_valued import FALSE, TRUE, UNKNOWN  # noqa: E402
from mcheck.verifier_v3 import analyze_p3  # noqa: E402


def occs(*forms):
    return [{"occ_id": f"o{i}", "form": f} for i, f in enumerate(forms)]


def main() -> int:
    rows = []

    # M2: book ABC, target ZZZ → False
    def closed_zzz(forms):
        return TRUE if forms == ["Z", "Z", "Z"] else FALSE

    m2 = m2_targets(occs("A", "B", "C"), closed_zzz, target_surfaces=["Z Z Z"], min_len=3)
    rows.append({"id": "M2_ZZZ_unreachable", "ok": m2["M2"] is False})

    # M2: duplicate need
    m2b = m2_targets(occs("A", "B", "C"), lambda f: TRUE if f == ["A", "A", "B"] else FALSE, ["A A B"], 3)
    rows.append({"id": "M2_two_copies", "ok": m2b["M2"] is False})

    # M2: longer than book
    m2c = m2_targets(occs("A", "B", "C"), lambda f: TRUE, ["A B C A"], 3)
    rows.append({"id": "M2_longer", "ok": m2c["M2"] is False})

    # M2: reachable valid
    def closed_abc(forms):
        return TRUE if len(forms) == 3 and sorted(forms) == ["A", "B", "C"] else FALSE

    m2d = m2_targets(occs("A", "B", "C"), closed_abc, ["A B C", "B C A"], 3)
    rows.append({"id": "M2_reachable", "ok": m2d["M2"] is True})

    # M2: empty targets
    m2e = m2_targets(occs("A", "B", "C"), closed_abc, [], 3)
    rows.append({"id": "M2_empty", "ok": m2e["M2"] is False and m2e.get("reason") == "empty_targets"})

    # M2: explicit targets required (no auto-derive)
    m2x = m2_targets(occs("A", "B", "C"), closed_abc, None, 3)
    rows.append({"id": "M2_explicit_required", "ok": m2x.get("reason") == "explicit_targets_required"})

    # M2: invalid grammar (never TRUE)
    m2f = m2_targets(occs("A", "B", "C"), lambda f: FALSE, ["A B C"], 3)
    rows.append({"id": "M2_invalid_closure", "ok": m2f["M2"] is False})

    # M3: only ABC closes → B and AC dead → M3_FALSE
    def closed_only_abc(forms):
        return TRUE if forms == ["A", "B", "C"] else FALSE

    m3 = m3_recoverability(occs("A", "B", "C"), closed_only_abc, 3)
    rows.append({"id": "M3_ABC_only", "ok": m3["M3_status"] == "M3_FALSE", "detail": m3})

    # M3: all perms close → M3_TRUE
    def closed_any3(forms):
        return TRUE if len(forms) >= 3 else FALSE

    m3b = m3_recoverability(occs("A", "B", "C"), closed_any3, 3)
    rows.append({"id": "M3_all_close", "ok": m3b["M3_status"] == "M3_TRUE"})

    # EXISTS_CLOSE: all UNKNOWN → EXISTS UNKNOWN not TRUE
    def closed_unk(forms):
        return UNKNOWN

    e = enumerate_p3(occs("A", "B", "C"), closed_unk, 3)
    rows.append({"id": "EXISTS_UNKNOWN", "ok": e["EXISTS_CLOSE"] == UNKNOWN and e["M4_status"] == "M4_UNKNOWN"})

    # B_kind upper bound: UNKNOWN@3 then TRUE@4
    def closed_u3(forms):
        if len(forms) == 3:
            return UNKNOWN
        if len(forms) == 4:
            return TRUE
        return FALSE

    e4 = enumerate_p3(occs("A", "B", "C", "D"), closed_u3, 3)
    v4 = analyze_p3(occs("A", "B", "C", "D"), closed_u3)
    rows.append({
        "id": "B_kind_upper",
        "ok": e4["M4_status"] == "M4_TRUE" and e4["B"] == 4 and e4["B_kind"] == "CERTIFIED_UPPER_BOUND",
        "enum": {"M4": e4["M4_status"], "B": e4["B"], "B_kind": e4["B_kind"]},
        "ver": {"M4": v4["M4_status"], "B": v4["B"]},
    })

    # min_len: TRUE at len 2 must not yield M4
    def closed_early(forms):
        return TRUE if len(forms) >= 2 else FALSE

    e2 = enumerate_p3(occs("A", "B", "C"), closed_early, 3)
    # at len2 TRUE ignored; at len3 TRUE → M4_TRUE with B=3
    rows.append({"id": "min_len_gate", "ok": e2["M4_status"] == "M4_TRUE" and e2["B"] == 3})

    report = {"passed": sum(1 for r in rows if r["ok"]), "n": len(rows), "rows": rows}
    (ROOT / "results" / "TEST_M2_M3_018.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"passed": report["passed"], "n": report["n"]}, indent=2))
    for r in rows:
        if not r["ok"]:
            print("FAIL", r)
    return 0 if report["passed"] == report["n"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
