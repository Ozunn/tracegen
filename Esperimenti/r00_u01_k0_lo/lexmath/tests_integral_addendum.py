"""Test A-H addendum profilazione integrale — prove prima/dopo, no hardcode."""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "p3c" / "results"

from lexmath.all_start_core import all_start_core  # noqa: E402
from lexmath.bidirectional import profiles_to_candidate_thoughts  # noqa: E402
from lexmath.catalog_load import candidate_formulations  # noqa: E402
from lexmath.diagnosis import diagnose  # noqa: E402
from lexmath.discovery_cpsat import discover_book, discover_mini_demo  # noqa: E402
from lexmath.math_profiles import profiles_for_catalog  # noqa: E402
from lexmath.property_status import KNOWN, UNKNOWN  # noqa: E402


def _pass(ok: bool) -> str:
    return "PASS" if ok else "FAIL"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    logs = []
    base = candidate_formulations(True)

    # A) proprieta' linguistica cambia costruzioni ammissibili
    cards_a = {
        "cura": {
            "letture": {"value": [{"category_hint": "SOSTANTIVO", "tag": "NOUN-F:s"}], "status": KNOWN},
            "n_letture": 1,
        }
    }
    before_a = profiles_to_candidate_thoughts(cards_a, limit=20)
    cards_a2 = {
        "cura": {
            "letture": {"value": [
                {"category_hint": "SOSTANTIVO", "tag": "NOUN-F:s"},
                {"category_hint": "VERBO_IMPERATIVO", "tag": "VER:impr+pres+2+s"},
            ], "status": KNOWN},
            "n_letture": 2,
        }
    }
    after_a = profiles_to_candidate_thoughts(cards_a2, limit=20)
    pats_b = {p["construction"]["pattern"] for p in before_a["proposals"]}
    pats_a = {p["construction"]["pattern"] for p in after_a["proposals"]}
    logs.append({
        "test": "A_linguistic_property_changes_constructions",
        "verdict": _pass(pats_a != pats_b or after_a["proposals_n"] > before_a["proposals_n"]),
        "before_patterns": sorted(pats_b),
        "after_patterns": sorted(pats_a),
        "before_n": before_a["proposals_n"],
        "after_n": after_a["proposals_n"],
    })

    # B) nuova lettura documentata -> nuove interazioni
    logs.append({
        "test": "B_new_reading_new_interactions",
        "verdict": _pass(after_a["proposals_n"] > before_a["proposals_n"]),
        "before": before_a["proposals_n"],
        "after": after_a["proposals_n"],
    })

    # C) rimuovere candidato cambia vincoli
    full = profiles_for_catalog(base)
    if base:
        drop = base[0][0]
        reduced_sents = [s for s in base if drop not in s]
        red = profiles_for_catalog(reduced_sents)
        logs.append({
            "test": "C_remove_candidate_changes_constraints",
            "verdict": _pass(
                full["D"] != red["D"]
                or full["continuation_sets_n"] != red["continuation_sets_n"]
                or len(full["starts"]) != len(red["starts"])
            ),
            "removed": drop,
            "before_D": full["D"],
            "after_D": red["D"],
        })
    else:
        logs.append({"test": "C_remove_candidate_changes_constraints", "verdict": "FAIL"})

    # D) aggiungere formulazione naturale cambia direzioni
    mini = [("alpha", "beta", "gamma")]
    before_d = profiles_for_catalog(mini)
    after_d = profiles_for_catalog(mini + [("alpha", "beta", "delta")])
    logs.append({
        "test": "D_add_formulation_changes_directions",
        "verdict": _pass(
            before_d["cards"]["beta"]["successors"] != after_d["cards"]["beta"]["successors"]
            or before_d["continuation_sets_n"] != after_d["continuation_sets_n"]
        ),
        "before_succ": before_d["cards"]["beta"]["successors"],
        "after_succ": after_d["cards"]["beta"]["successors"],
    })

    # E) pagine/densita' -> ricerca differente
    demo = discover_mini_demo()
    logs.append({
        "test": "E_params_change_solver_search",
        "verdict": _pass(bool(demo.get("different_search")) and not demo.get("hardcoded_solution")),
        "demo": demo,
    })

    # F) configurazione incompatibile rifiutata
    bad = discover_book(base, P=100, d=60, r=25, K=1, time_limit=5)
    logs.append({
        "test": "F_incompatible_rejected",
        "verdict": _pass(bad.get("status") == "INFEASIBLE" and bad.get("certificate") is None),
        "status": bad.get("status"),
        "reason": (bad.get("counterexample") or {}).get("reason"),
    })

    # G) nessuna soluzione preimpostata
    logs.append({
        "test": "G_no_hardcoded_solution",
        "verdict": _pass(
            bad.get("hardcoded_solution") is False
            and demo.get("hardcoded_solution") is False
        ),
    })

    # H) cause di impossibilita'
    diag = diagnose(base, 100, 60, 25, 1)
    core, hist = all_start_core(base)
    logs.append({
        "test": "H_diagnosis_finds_causes",
        "verdict": _pass(
            len(diag.get("quali_parole_non_possono_iniziare") or []) > 0
            and diag.get("preflight_all_start_core", {}).get("nucleo_vuoto") is True
            and len(core) == 0
        ),
        "non_starts_n": len(diag.get("quali_parole_non_possono_iniziare") or []),
        "hist_tail": hist[-1] if hist else None,
    })

    report = {
        "PASS": sum(1 for x in logs if x.get("verdict") == "PASS"),
        "FAIL": sum(1 for x in logs if x.get("verdict") == "FAIL"),
        "tests": logs,
        "LOCK": False,
        "NOTE": "prove prima/dopo; nessuna soluzione hardcoded",
    }
    (OUT / "TESTS_INTEGRAL_ADDENDUM.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({"PASS": report["PASS"], "FAIL": report["FAIL"]}, indent=2))
    return 0 if report["FAIL"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
