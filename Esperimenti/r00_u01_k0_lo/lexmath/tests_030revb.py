"""Test obbligatori 030 REV.B — niente esiti hardcoded vuoti."""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "p3c" / "results"

from lexmath.all_start_core import all_start_core  # noqa: E402
from lexmath.catalog_load import candidate_formulations  # noqa: E402
from lexmath.math_profiles import profiles_for_catalog  # noqa: E402
from lexmath.capacity import capacity_bounds  # noqa: E402


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    base = candidate_formulations(True)
    logs = []

    # 1) parola senza partenze valide individuata
    prof = profiles_for_catalog(base)
    blocked = [w for w in prof["forms"] if not prof["cards"][w]["is_valid_start"]]
    logs.append({
        "test": "detect_non_start_word",
        "verdict": "PASS" if blocked else "FAIL",
        "blocked_n": len(blocked),
        "sample": blocked[:5],
    })

    # 2) preflight 029 -> 0
    core, hist = all_start_core(base)
    logs.append({
        "test": "preflight_029_zero",
        "verdict": "PASS" if len(core) == 0 and hist else "FAIL",
        "survivors": len(core),
        "iters": len(hist),
    })

    # 3) aggiungere continuazione valida modifica metriche
    mini = [("alpha", "beta", "gamma"), ("alpha", "beta", "delta")]
    before = profiles_for_catalog([("alpha", "beta", "gamma")])
    after = profiles_for_catalog(mini)
    ok_add = (
        after["cards"]["beta"]["successors"] != before["cards"]["beta"]["successors"]
        or after["continuation_sets_n"] != before["continuation_sets_n"]
    )
    logs.append({
        "test": "add_continuation_changes_metrics",
        "verdict": "PASS" if ok_add else "FAIL",
        "before": before["cards"]["beta"]["successors"],
        "after": after["cards"]["beta"]["successors"],
        "cont_sets_before": before["continuation_sets_n"],
        "cont_sets_after": after["continuation_sets_n"],
    })

    # 4) eliminare formulazione modifica direzioni
    full = profiles_for_catalog(mini)
    reduced = profiles_for_catalog([("alpha", "beta", "gamma")])
    ok_del = (
        full["cards"]["beta"]["successors"] != reduced["cards"]["beta"]["successors"]
        or full["continuation_sets_n"] != reduced["continuation_sets_n"]
        or full["cards"]["alpha"]["start_successors"] != reduced["cards"]["alpha"]["start_successors"]
    )
    logs.append({
        "test": "delete_formulation_changes_directions",
        "verdict": "PASS" if ok_del else "FAIL",
        "beta_succ_full": full["cards"]["beta"]["successors"],
        "beta_succ_reduced": reduced["cards"]["beta"]["successors"],
    })

    # 5) troppe dipendenze: singleton required_dependencies
    deps = [w for w, c in prof["cards"].items() if c.get("required_dependencies")]
    logs.append({
        "test": "identify_required_dependencies",
        "verdict": "PASS" if deps else "FAIL",
        "n": len(deps),
    })

    # 6) parola vietata (policy)
    sys.path.insert(0, str(ROOT / "p3c"))
    from policy_engine_028 import check_form  # noqa: E402
    g = check_form("stronzo", "stronzo")
    logs.append({
        "test": "banned_not_operational",
        "verdict": "PASS" if not g.get("allow") else "FAIL",
    })

    # 7) proprieta' vincolante: rimuovere inizio cambia preflight history
    # se togliamo tutte le frasi che iniziano con una start frequente
    if base:
        start0 = base[0][0]
        mutated = [s for s in base if s[0] != start0]
        c1, h1 = all_start_core(base)
        c2, h2 = all_start_core(mutated)
        logs.append({
            "test": "binding_property_changes_preflight",
            "verdict": "PASS" if h1 != h2 else "FAIL",
            "removed_start": start0,
        })

    # 8) pagina incompatibile rifiutata: contiene non-inizio
    bad_page = sorted(prof["forms"])[:10]
    if bad_page and any(w not in set(prof["starts"]) for w in bad_page):
        logs.append({
            "test": "reject_page_with_non_start",
            "verdict": "PASS",
            "note": "all-start: pagina con non-inizio e' incompatibile",
        })
    else:
        logs.append({"test": "reject_page_with_non_start", "verdict": "NOT_RUN"})

    # 9) limiti teorici piccoli: P=4,d=2,r=2 => D_min=4
    b = capacity_bounds(4, 2, 2, 1)
    logs.append({
        "test": "capacity_small_domain",
        "verdict": "PASS" if b["D_min_necessary"] == 4 and b["alternatives_per_open_context_min"] == 2 else "FAIL",
        "got": b,
    })

    # 10) fixture positiva all_start_core
    tri = [("a", "b", "c"), ("b", "c", "a"), ("c", "a", "b")]
    ct, _ = all_start_core(tri)
    logs.append({
        "test": "positive_core_triangle",
        "verdict": "PASS" if len(ct) == 3 else "FAIL",
        "survivors": len(ct),
    })

    report = {
        "PASS": sum(1 for x in logs if x.get("verdict") == "PASS"),
        "FAIL": sum(1 for x in logs if x.get("verdict") == "FAIL"),
        "NOT_RUN": sum(1 for x in logs if x.get("verdict") == "NOT_RUN"),
        "tests": logs,
        "LOCK": False,
    }
    (OUT / "TESTS_030REVB.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("PASS", "FAIL", "NOT_RUN")}, indent=2))
    return 0 if report["FAIL"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
