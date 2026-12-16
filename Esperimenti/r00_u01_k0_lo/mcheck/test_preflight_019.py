"""Preflight PROMPT 019: M2 before/after, M3 UNKNOWN, min_len, certifier."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from certificate.certifier_v6 import compute_expected, verify_bundle  # noqa: E402
from mcheck.analyze_k03 import analyze_config, editorial_gate, m2_targets, m3_recoverability  # noqa: E402
from mcheck.independent_enum_v2 import enumerate_p3  # noqa: E402
from mcheck.three_valued import FALSE, TRUE, UNKNOWN  # noqa: E402
from mcheck.verifier_v3 import analyze_p3  # noqa: E402


def occs(*forms):
    return [{"occ_id": f"o{i}", "form": f} for i, f in enumerate(forms)]


def main() -> int:
    rows = []

    # A. M2 before/after: ABC and ABCD close; target ABCD
    def closed_abcd(forms):
        if forms == ["A", "B", "C"] or forms == ["A", "B", "C", "D"]:
            return TRUE
        return FALSE

    m2 = m2_targets(occs("A", "B", "C", "D"), closed_abcd, ["A B C D"], 3, allow_post_closure=True)
    rows.append({
        "id": "M2_ABCD_before_false_post_true",
        "ok": m2["M2_BEFORE_FIRST_CLOSURE"] is False and m2["M2_ALLOW_POST_CLOSURE"] is True,
        "detail": {"before": m2["M2_BEFORE_FIRST_CLOSURE"], "post": m2["M2_ALLOW_POST_CLOSURE"]},
    })

    # M2 requires explicit targets
    m2e = m2_targets(occs("A", "B", "C"), lambda f: TRUE, None, 3)
    rows.append({"id": "M2_explicit_required", "ok": m2e.get("reason") == "explicit_targets_required"})

    # B. M3 UNKNOWN@3 FALSE@4 → M3_UNKNOWN not M3_FALSE; M4_UNKNOWN
    def closed_u3f4(forms):
        if len(forms) == 3:
            return UNKNOWN
        if len(forms) == 4:
            return FALSE
        return FALSE

    gated = editorial_gate(closed_u3f4, 3)
    m3 = m3_recoverability(occs("A", "B", "C", "D"), gated, 3)
    e = enumerate_p3(occs("A", "B", "C", "D"), gated, 3)
    rows.append({
        "id": "M3_UNKNOWN_not_FALSE",
        "ok": m3["M3_status"] == "M3_UNKNOWN" and e["M4_status"] == "M4_UNKNOWN",
        "detail": {"M3": m3["M3_status"], "M4": e["M4_status"]},
    })

    # C. min_len: UNKNOWN under 3 is not editorial closure
    def closed_unk_early(forms):
        return UNKNOWN

    g2 = editorial_gate(closed_unk_early, 3)
    rows.append({"id": "min_len_UNKNOWN", "ok": g2(["A"]) == FALSE and g2(["A", "B"]) == FALSE and g2(["A", "B", "C"]) == UNKNOWN})

    # regression M3 ABC-only
    def only_abc(forms):
        return TRUE if forms == ["A", "B", "C"] else FALSE

    m3b = m3_recoverability(occs("A", "B", "C"), only_abc, 3)
    rows.append({"id": "M3_ABC_only_FALSE", "ok": m3b["M3_status"] == "M3_FALSE"})

    # D. certifier: language empty with matching hash must fail content check
    pack = compute_expected(ROOT, write_language=True)
    good = pack["cert"]
    r0 = verify_bundle(ROOT, good)
    rows.append({"id": "cert_live_ok", "ok": r0["verdict"] == "OK" and r0.get("integrity") == "OK"})

    # language replaced by {} with hash updated
    import hashlib
    import shutil
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        work = Path(td) / "w"
        shutil.copytree(ROOT, work, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "results_k0*_frozen", ".git", "*.zip"))
        lang = work / "results" / "LANGUAGE_K0.json"
        lang.write_text("{}\n", encoding="utf-8")
        c = json.loads(json.dumps(good))
        c["hashes_sha256"]["language"] = hashlib.sha256(lang.read_bytes()).hexdigest()
        r1 = verify_bundle(work, c)
        rows.append({"id": "cert_lang_empty_reject", "ok": r1["verdict"] == "REJECT", "failures": r1.get("failures", [])[:4]})

        # min_len=9 in config with hash updated
        cfgp = work / "book" / "config_k0.json"
        cfg = json.loads(cfgp.read_text(encoding="utf-8"))
        cfg["min_len"] = 9
        cfgp.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
        c2 = json.loads(json.dumps(good))
        c2["hashes_sha256"]["config"] = hashlib.sha256(cfgp.read_bytes()).hexdigest()
        # restore language for this test
        shutil.copy(ROOT / "results" / "LANGUAGE_K0.json", lang)
        c2["hashes_sha256"]["language"] = hashlib.sha256(lang.read_bytes()).hexdigest()
        r2 = verify_bundle(work, c2)
        rows.append({"id": "cert_min_len9_reject", "ok": r2["verdict"] == "REJECT", "failures": r2.get("failures", [])[:4]})

    # malformed types → REJECT not TypeError
    c3 = json.loads(json.dumps(good))
    c3["version"] = ["k0.5"]
    try:
        r3 = verify_bundle(ROOT, c3)
        rows.append({"id": "cert_version_list_reject", "ok": r3["verdict"] == "REJECT"})
    except TypeError as ex:
        rows.append({"id": "cert_version_list_reject", "ok": False, "err": str(ex)})

    c4 = json.loads(json.dumps(good))
    c4["hashes_sha256"] = 3
    try:
        r4 = verify_bundle(ROOT, c4)
        rows.append({"id": "cert_hashes_number_reject", "ok": r4["verdict"] == "REJECT"})
    except TypeError as ex:
        rows.append({"id": "cert_hashes_number_reject", "ok": False, "err": str(ex)})

    # book with M4 false: integrity may OK but not book_certified
    # (covered by certifier report fields when props fail)

    report = {"passed": sum(1 for r in rows if r["ok"]), "n": len(rows), "rows": rows}
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "TEST_PREFLIGHT_019.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"passed": report["passed"], "n": report["n"]}, indent=2))
    for r in rows:
        if not r["ok"]:
            print("FAIL", r)
    return 0 if report["passed"] == report["n"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
