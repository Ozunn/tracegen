"""Ablation GPT A–J: una sola variabile per test; CLOSED deve fallire dove richiesto."""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from compose.closed_k03 import evaluate_forms  # noqa: E402
from compose.engine_k03 import analyze_sequence, compile_L  # noqa: E402
from lexobj.loader_v3 import load_db  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402


def copy_data(base: Path) -> Path:
    dst = base / "data"
    shutil.copytree(ROOT / "lexobj" / "data", dst)
    return dst


def rewrite(path: Path, fn) -> None:
    rows = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in fn(rows)) + "\n", encoding="utf-8")


def closed_ok(db, forms=("tutto", "cambia", "oggi")) -> bool:
    return evaluate_forms(list(forms), db=db)["closed"] == TRUE


def main() -> int:
    base_db = load_db()
    assert closed_ok(base_db)
    rows = []
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)

        # A subject number Pl only
        d = copy_data(td / "A")
        rewrite(d / "READINGS.jsonl", lambda rs: [
            {**r, "features": {**r["features"], "num": "Pl"}} if r["reading_id"] == "reading:tutto:indef" else r for r in rs
        ])
        rows.append({"id": "A_subj_num_Pl", "closed": closed_ok(load_db(d)), "expect_false": True})

        # B remove all verb features
        d = copy_data(td / "B")
        rewrite(d / "READINGS.jsonl", lambda rs: [
            {**r, "features": {}} if r["reading_id"] == "reading:cambia:v1" else r for r in rs
        ])
        rows.append({"id": "B_verb_features_empty", "closed": closed_ok(load_db(d)), "expect_false": True})

        # C frame required_args OBJ
        d = copy_data(td / "C")
        rewrite(d / "FRAMES.jsonl", lambda rs: [
            {**r, "required_args": ["OBJ"]} if r["frame_id"] == "cambiare:F_V1" else r for r in rs
        ])
        rows.append({"id": "C_frame_requires_OBJ", "closed": closed_ok(load_db(d)), "expect_false": True})

        # D delete frames registry
        d = copy_data(td / "D")
        (d / "FRAMES.jsonl").write_text("", encoding="utf-8")
        try:
            load_db(d)
            rows.append({"id": "D_frames_empty", "closed": True, "expect_false": True, "loader_rejected": False})
        except ValueError:
            rows.append({"id": "D_frames_empty", "closed": False, "expect_false": True, "loader_rejected": True})

        # E delete senses
        d = copy_data(td / "E")
        (d / "SENSES.jsonl").write_text("", encoding="utf-8")
        try:
            load_db(d)
            rows.append({"id": "E_senses_empty", "closed": True, "expect_false": True, "loader_rejected": False})
        except ValueError:
            rows.append({"id": "E_senses_empty", "closed": False, "expect_false": True, "loader_rejected": True})

        # F delete rules
        d = copy_data(td / "F")
        (d / "RULES.jsonl").write_text("", encoding="utf-8")
        try:
            load_db(d)
            rows.append({"id": "F_rules_empty", "closed": True, "expect_false": True, "loader_rejected": False})
        except ValueError:
            rows.append({"id": "F_rules_empty", "closed": False, "expect_false": True, "loader_rejected": True})

        # G adv scope NP
        d = copy_data(td / "G")
        rewrite(d / "READINGS.jsonl", lambda rs: [
            {**r, "scope": "NP"} if r["reading_id"] == "reading:oggi:adv" else r for r in rs
        ])
        rows.append({"id": "G_adv_scope_NP", "closed": closed_ok(load_db(d)), "expect_false": True})

        # H subject_ok False
        d = copy_data(td / "H")
        rewrite(d / "READINGS.jsonl", lambda rs: [
            {**r, "subject_ok": False} if r["reading_id"] == "reading:tutto:indef" else r for r in rs
        ])
        rows.append({"id": "H_subject_ok_false", "closed": closed_ok(load_db(d)), "expect_false": True})

        # I reading REJECTED
        d = copy_data(td / "I")
        rewrite(d / "READINGS.jsonl", lambda rs: [
            {**r, "status": "REJECTED"} if r["reading_id"] == "reading:cambia:v1" else r for r in rs
        ])
        rows.append({"id": "I_reading_REJECTED", "closed": closed_ok(load_db(d)), "expect_false": True})

        # J order_capabilities VS only — SV sequence must fail; VS may pass
        d = copy_data(td / "J")
        rewrite(d / "READINGS.jsonl", lambda rs: [
            {**r, "order_capabilities": ["VS"]} if r["reading_id"] == "reading:cambia:v1" else r for r in rs
        ])
        dbj = load_db(d)
        sv = closed_ok(dbj, ("tutto", "cambia", "oggi"))
        vs = closed_ok(dbj, ("cambia", "tutto", "oggi"))
        L = compile_L(dbj)
        rows.append({
            "id": "J_order_VS_only",
            "sv_closed": sv,
            "vs_closed": vs,
            "L_has_sv": "tutto cambia oggi" in L["L_CLOSED"],
            "L_has_vs": "cambia tutto oggi" in L["L_CLOSED"],
            "ok": (sv is False) and (vs is True) and ("tutto cambia oggi" not in L["L_CLOSED"]) and ("cambia tutto oggi" in L["L_CLOSED"]),
            "expect_false": False,
        })

    for r in rows:
        if r["id"] == "J_order_VS_only":
            r["pass"] = r["ok"]
        else:
            # closed False OR loader rejected
            r["pass"] = (r.get("closed") is False) or r.get("loader_rejected") is True
    report = {"rows": rows, "all_pass": all(r["pass"] for r in rows), "baseline_closed": True}
    (ROOT / "results" / "ABLATION_016.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"all_pass": report["all_pass"], "n": len(rows)}, indent=2))
    for r in rows:
        print(r["id"], "OK" if r["pass"] else "FAIL", r)
    return 0 if report["all_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
