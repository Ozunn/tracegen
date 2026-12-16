"""Ablation GPT residue A–F (PROMPT 017)."""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from compose.closed_k03 import evaluate_forms  # noqa: E402
from compose.engine_k03 import analyze_sequence  # noqa: E402
from lexobj.loader_v3 import load_db  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402


def copy_data(base: Path) -> Path:
    dst = base / "data"
    shutil.copytree(ROOT / "lexobj" / "data", dst)
    return dst


def rewrite(path: Path, fn) -> None:
    rows = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in fn(rows)) + "\n", encoding="utf-8")


def closed_ok(db, forms=("dentro", "nasce", "quiete")) -> bool:
    return evaluate_forms(list(forms), db=db)["closed"] == TRUE


def main() -> int:
    assert closed_ok(load_db())
    rows = []
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        # A R_LOC.status REJECTED
        d = copy_data(td / "A")
        rewrite(d / "RULES.jsonl", lambda rs: [{**r, "status": "REJECTED"} if r["rule_id"] == "R_LOC_UNACC_N" else r for r in rs])
        rows.append({"id": "A_rule_REJECTED", "closed": closed_ok(load_db(d)), "expect_false": True})

        # B R_LOC.order SV_ONLY
        d = copy_data(td / "B")
        rewrite(d / "RULES.jsonl", lambda rs: [{**r, "order": "SV_ONLY"} if r["rule_id"] == "R_LOC_UNACC_N" else r for r in rs])
        db = load_db(d)
        rows.append({
            "id": "B_order_SV_ONLY",
            "vs": closed_ok(db, ("nasce", "quiete", "dentro")),
            "sv": closed_ok(db, ("quiete", "nasce", "dentro")),
            "ok": (not closed_ok(db, ("nasce", "quiete", "dentro"))) and closed_ok(db, ("quiete", "nasce", "dentro")),
        })

        # C empty evidence
        d = copy_data(td / "C")
        (d / "EVIDENCE_REGISTRY.jsonl").write_text("", encoding="utf-8")
        rows.append({"id": "C_evidence_empty", "closed": closed_ok(load_db(d)), "expect_false": True})

        # D dentro combinatory_type N
        d = copy_data(td / "D")
        rewrite(d / "READINGS.jsonl", lambda rs: [{**r, "combinatory_type": "N"} if r["reading_id"] == "reading:dentro:adv" else r for r in rs])
        rows.append({"id": "D_dentro_type_N", "closed": closed_ok(load_db(d)), "expect_false": True})

        # E person 99 both
        d = copy_data(td / "E")
        def mut_e(rs):
            for r in rs:
                if r["reading_id"] in {"reading:quiete:n:bare", "reading:nasce:v1"}:
                    r["features"] = {**r.get("features", {}), "pers": 99, "num": "Sg"}
            return rs
        rewrite(d / "READINGS.jsonl", mut_e)
        rows.append({"id": "E_person_99", "closed": closed_ok(load_db(d)), "expect_false": True})

        # F quiete UNKNOWN
        d = copy_data(td / "F")
        rewrite(d / "READINGS.jsonl", lambda rs: [{**r, "status": "UNKNOWN"} if r["reading_id"] == "reading:quiete:n:bare" else r for r in rs])
        st = analyze_sequence(load_db(d), ["dentro", "nasce", "quiete"]).get("status")
        rows.append({"id": "F_quiete_UNKNOWN", "status": st, "ok": st == "OUT_OF_DOMAIN"})

    for r in rows:
        if "ok" in r:
            r["pass"] = r["ok"]
        else:
            r["pass"] = r.get("closed") is False
    report = {"rows": rows, "all_pass": all(r["pass"] for r in rows)}
    (ROOT / "results" / "ABLATION_017.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"all_pass": report["all_pass"]}, indent=2))
    for r in rows:
        print(r["id"], "OK" if r["pass"] else "FAIL", r)
    return 0 if report["all_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
