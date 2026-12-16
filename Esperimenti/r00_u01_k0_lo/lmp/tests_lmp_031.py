"""Test LMP 031: campi, limiti, unifier, schede, no hardcode."""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))
OUT = LAB / "p3c" / "results"
DB = LAB / "p3c" / "data" / "morphit_048.sqlite"

from lmp.capacity_lmp import example_spec, independent_fixture_small  # noqa: E402
from lmp.fields_registry import load_fields_registry  # noqa: E402
from lmp.resource_inventory import parse_sources_md, write_registry  # noqa: E402
from lmp.unifier import demo_cura  # noqa: E402
from lexmath.integral_profile import morph_all_readings  # noqa: E402


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    logs = []
    reg = load_fields_registry()
    logs.append({
        "test": "fields_173",
        "verdict": "PASS" if reg["fields_n"] == 173 else "FAIL",
        "n": reg["fields_n"],
        "by_area": reg["by_area"],
    })
    rows = parse_sources_md()
    logs.append({
        "test": "sources_not_empty",
        "verdict": "PASS" if len(rows) >= 30 else "FAIL",
        "n": len(rows),
    })
    summary = write_registry()
    logs.append({
        "test": "registry_written",
        "verdict": "PASS" if summary["n_resources"] >= 30 else "FAIL",
        "by_state": summary["by_state"],
    })
    ex = example_spec()
    logs.append({
        "test": "math_example_LMP_SPEC",
        "verdict": "PASS" if ex["match"] else "FAIL",
        "got": {
            "D": ex["K1"]["D_min_necessary"],
            "b1": ex["K1"]["b_alternatives_min"],
            "F1": ex["K1"]["F_min_necessary"],
            "b2": ex["K2"]["b_alternatives_min"],
            "F2": ex["K2"]["F_min_necessary"],
        },
    })
    fix = independent_fixture_small()
    logs.append({"test": "math_fixture_small", "verdict": "PASS" if fix["PASS"] else "FAIL", "bounds": fix["bounds"]})

    con = sqlite3.connect(str(DB)) if DB.exists() else None
    morph = morph_all_readings("cura", con) if con else []
    if con:
        con.close()
    cura = demo_cura(morph)
    logs.append({
        "test": "unifier_cura_multiple_readings",
        "verdict": "PASS" if cura.get("preserves_multiple_readings") and cura.get("different_outcomes") else "FAIL",
        "readings_n": cura.get("readings_n"),
        "different_outcomes": cura.get("different_outcomes"),
    })

    sheets = LAB / "p3c" / "candidates" / "LMP_SHEETS_SUMMARY.jsonl"
    if sheets.exists():
        n = sum(1 for x in sheets.read_text(encoding="utf-8").splitlines() if x.strip())
        logs.append({
            "test": "every_candidate_sheet_file",
            "verdict": "PASS" if n > 0 else "FAIL",
            "sheets_n": n,
        })
    else:
        logs.append({"test": "every_candidate_sheet_file", "verdict": "FAIL", "note": "run_g1 first"})

    integ = (Path(__file__).resolve().parents[3] / "Evergreen" / "LMP" / "LMP_IMPORT_INTEGRITY.json")
    if integ.exists():
        data = json.loads(integ.read_text(encoding="utf-8"))
        logs.append({
            "test": "lmp_docs_imported",
            "verdict": "PASS" if data.get("fields_n") == 173 and all(
                (data.get("files") or {}).get(k, {}).get("exists") for k in (
                    "README.md", "LMP_SPEC.md", "LMP_FIELDS.json", "LMP_SOURCES.md"
                )
            ) else "FAIL",
            "zip_match_expected": data.get("zip_match_expected"),
            "NOTE": "SHA zip atteso puo' differire se ZIP originale non presente; file content importati",
        })

    report = {
        "PASS": sum(1 for x in logs if x.get("verdict") == "PASS"),
        "FAIL": sum(1 for x in logs if x.get("verdict") == "FAIL"),
        "tests": logs,
        "LOCK": False,
        "LMP_AUTO_APPROVED": False,
    }
    (OUT / "TESTS_LMP_031.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"PASS": report["PASS"], "FAIL": report["FAIL"]}, indent=2))
    return 0 if report["FAIL"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
