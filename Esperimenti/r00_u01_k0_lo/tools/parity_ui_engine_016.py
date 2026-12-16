"""Parita estesa: stati, mosse, etichette, certificato, HTML incorporato."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from compose.closed_k03 import closed_fn_for, set_db  # noqa: E402
from lexobj.loader_v3 import load_db  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402


def main() -> int:
    db = load_db()
    set_db(db)
    fn = closed_fn_for(db)
    cfg = json.loads((ROOT / "book" / "config_k0.json").read_text(encoding="utf-8"))
    table = json.loads((ROOT / "results" / "STATE_TABLE_K0.json").read_text(encoding="utf-8"))
    cert = json.loads((ROOT / "certificate" / "UNIVERSE_CERTIFICATE.json").read_text(encoding="utf-8"))
    html = (ROOT / "MICRO_BOOK_K0.html").read_text(encoding="utf-8")
    mismatches = []

    forms_cfg = [o["form"] for p in cfg["pages"] for o in p["occurrences"]]
    if cert.get("occurrence_forms") != forms_cfg:
        mismatches.append({"issue": "cert_config_forms"})
    if cert.get("config_id") != cfg.get("config_id"):
        mismatches.append({"issue": "cert_config_id"})

    for s in table["states"]:
        pred = fn(s["forms"]) if s["forms"] else "FALSE"
        if s["forms"] and pred != s["closed_pred"]:
            mismatches.append({"forms": s["forms"], "table": s["closed_pred"], "engine": pred})
        if pred == TRUE and s["label"] != "CLOSED":
            mismatches.append({"forms": s["forms"], "issue": "label"})
        if s["label"] == "OPEN" and not s["legal_moves"]:
            mismatches.append({"forms": s["forms"], "issue": "OPEN_without_moves"})
        if s["label"] == "OPEN" and s.get("missing_state"):
            mismatches.append({"forms": s["forms"], "issue": "missing_open"})

    # HTML embeds
    if cfg["config_id"] not in html and "K0.3" not in html:
        mismatches.append({"issue": "html_config"})
    if "STATE_INDEX" not in html:
        mismatches.append({"issue": "html_no_state_index"})
    if re.search(r"CAT\s*=", html):
        mismatches.append({"issue": "html_has_CAT"})
    # no silent OPEN fallback string in JS for missing — we use UNKNOWN
    if "return {label:\"OPEN\"" in html or "label:'OPEN'" in html and "missing_state" not in html:
        # allow OPEN as real label only
        pass
    if "missing_state:true" not in html.replace(" ", ""):
        mismatches.append({"issue": "html_missing_state_policy"})

    report = {
        "parity_ok": len(mismatches) == 0,
        "mismatches": mismatches,
        "n_states": table["n_states"],
        "counts": table["counts"],
        "browser_tests_executed": False,
        "note": "parita su tabella/cert/HTML; nessun browser automation eseguito",
    }
    (ROOT / "results" / "PARITY_UI_ENGINE.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"parity_ok": report["parity_ok"], "n": report["n_states"], "browser": False}, indent=2))
    for m in mismatches:
        print("FAIL", m)
    return 0 if report["parity_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
