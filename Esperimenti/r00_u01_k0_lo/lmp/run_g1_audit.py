"""Gate G1 (+ ponte G2/G3/G5 minimo): audit LMP completo e riproducibile."""
from __future__ import annotations

import json
import sqlite3
import sys
import time
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
TRACE = LAB.parents[1]
sys.path.insert(0, str(LAB))

from lmp.capacity_lmp import example_spec, independent_fixture_small, lmp_bounds  # noqa: E402
from lmp.fields_registry import load_fields_registry  # noqa: E402
from lmp.gf_probe_031 import probe as gf_probe  # noqa: E402
from lmp.profile_lmp import profile_candidates_lmp  # noqa: E402
from lmp.resource_inventory import write_registry  # noqa: E402
from lmp.unifier import demo_cura, readings_from_morph  # noqa: E402
from lexmath.integral_profile import morph_all_readings  # noqa: E402
from lexmath.all_start_core import all_start_core  # noqa: E402
from lexmath.catalog_load import candidate_formulations  # noqa: E402
from lexmath.diagnosis import diagnose  # noqa: E402

OUT = LAB / "p3c" / "results"
EVER = TRACE / "Evergreen" / "LMP"
DB = LAB / "p3c" / "data" / "morphit_048.sqlite"


def write_grammar_jsonl() -> int:
    rows = []
    for line in (EVER / "ITALIAN_GRAMMAR_COVERAGE.md").read_text(encoding="utf-8").splitlines():
        if not line.startswith("|") or "Fenomeno" in line or line.startswith("|---"):
            continue
        parts = [c.strip() for c in line.strip("|").split("|")]
        if len(parts) >= 4:
            rows.append({
                "phenomenon": parts[0],
                "state": parts[1],
                "source": parts[2],
                "notes": parts[3],
            })
    (EVER / "ITALIAN_GRAMMAR_COVERAGE.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8"
    )
    return len(rows)


def write_research_jsonl() -> None:
    rows = [
        {
            "id": "031-001", "problem": "import LMP evergreen", "date": "2026-12-10",
            "sources": ["LMP_SPEC", "LMP_FIELDS", "LMP_SOURCES"], "decision": "import Evergreen/LMP",
            "implementation": "Evergreen/LMP/*", "tests": ["LMP_IMPORT_INTEGRITY.json"],
        },
        {
            "id": "031-002", "problem": "inventario risorse", "date": "2026-12-10",
            "sources": ["LMP_SOURCES.md"], "decision": "registry stati distinti",
            "implementation": "lmp/resource_inventory.py", "tests": ["run_g1_audit"],
        },
        {
            "id": "031-003", "problem": "limite F", "date": "2026-12-10",
            "sources": ["LMP_SPEC §7"], "decision": "capacity_lmp",
            "implementation": "lmp/capacity_lmp.py", "tests": ["example_spec match"],
        },
        {
            "id": "031-004", "problem": "unificazione polisemia", "date": "2026-12-10",
            "sources": ["Morph-it", "HPSG ref"], "decision": "unifier multi-lettura",
            "implementation": "lmp/unifier.py", "tests": ["demo_cura"],
        },
    ]
    (EVER / "RESEARCH_LEDGER.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8"
    )


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    fields = load_fields_registry()
    res_sum = write_registry()
    write_research_jsonl()
    grammar_n = write_grammar_jsonl()
    gf = gf_probe()
    # profilazione (puo' richiedere decine di secondi)
    prof = profile_candidates_lmp()
    # cura unifier
    con = sqlite3.connect(str(DB)) if DB.exists() else None
    cura_morph = morph_all_readings("cura", con) if con else []
    if con:
        con.close()
    cura = demo_cura(cura_morph)
    math_ex = example_spec()
    fix = independent_fixture_small()
    sents = candidate_formulations(True)
    core, hist = all_start_core(sents)
    diag = diagnose(sents, 100, 60, 25, 1)
    bounds = lmp_bounds(100, 60, 25, 1, 3)

    coverage = {
        "resources_studied": res_sum["n_resources"],
        "resources_by_state": res_sum["by_state"],
        "fields_registry_n": fields["fields_n"],
        "fields_by_area": fields["by_area"],
        "dictionary_forms_morphit": None,
        "candidates_n": prof["candidates_n"],
        "candidates_with_sheet": prof["sheets_n"],
        "every_candidate_has_sheet": prof["every_candidate_has_sheet"],
        "fact_status_counts": prof["fact_status_counts"],
        "grammar_phenomena_n": grammar_n,
        "gf": {"state": gf.get("state"), "exe": gf.get("gf_exe"), "pgf": gf.get("pgf")},
        "math_bounds_100x60": bounds,
        "math_example_match_spec": math_ex["match"],
        "all_start_survivors": len(core),
        "discovery_ready": False,
        "book_autonomous_config_found": False,
        "LOCK": False,
        "gates": {
            "G1_AUDIT": "DONE",
            "G2_ACQUIRE": "PARTIAL",
            "G3_PROFILE": "PARTIAL",
            "G4_ENGINE": "PARTIAL",
            "G5_MATH": "PARTIAL",
            "G6_SYNTHESIS": "BLOCKED_preflight_empty",
        },
        "NOTE": (
            "fondamenta LMP avviate; molte risorse solo STUDIED; "
            "sintesi libro non avviata perche' nucleo all-start vuoto"
        ),
    }
    if DB.exists():
        con = sqlite3.connect(str(DB))
        coverage["dictionary_forms_morphit"] = con.execute(
            "SELECT COUNT(DISTINCT form) FROM morph"
        ).fetchone()[0]
        con.close()

    (OUT / "LMP_COVERAGE_REPORT.json").write_text(
        json.dumps(coverage, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (EVER / "LMP_COVERAGE_REPORT.json").write_text(
        json.dumps(coverage, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (OUT / "LMP_UNIFIER_CURA.json").write_text(
        json.dumps(cura, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (OUT / "LMP_GF_PROBE.json").write_text(json.dumps(gf, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / "LMP_MATH_BOUNDS.json").write_text(
        json.dumps({"example": math_ex, "fixture": fix, "primary": bounds}, indent=2) + "\n",
        encoding="utf-8",
    )
    summary = {
        "elapsed_s": round(time.perf_counter() - t0, 4),
        "fields_n": fields["fields_n"],
        "resources_n": res_sum["n_resources"],
        "resources_by_state": res_sum["by_state"],
        "candidates_sheets": prof["sheets_n"],
        "cura_readings": cura.get("readings_n"),
        "unifier_different_outcomes": cura.get("different_outcomes"),
        "math_match": math_ex["match"],
        "all_start_survivors": len(core),
        "diag_non_starts": len(diag.get("quali_parole_non_possono_iniziare") or []),
        "gates": coverage["gates"],
        "LOCK": False,
        "LMP_AUTO_APPROVED": False,
    }
    (OUT / "RUN_LMP_G1_031.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
