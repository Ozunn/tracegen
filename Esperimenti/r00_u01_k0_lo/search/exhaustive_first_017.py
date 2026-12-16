"""Riproduce ricerca GPT su FIRST(L) con ripetizione; riesegue dopo correzioni."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from compose.closed_k03 import closed_fn_for, set_db  # noqa: E402
from compose.engine_k03 import compile_L  # noqa: E402
from lexobj.loader_v3 import load_db  # noqa: E402
from mcheck.analyze_k03 import analyze_config  # noqa: E402


def sat_for_multiset(forms: tuple[str, ...], fn) -> bool:
    occ = [{"occ_id": f"o{i}", "form": f} for i, f in enumerate(forms)]
    pages = [{"page_id": f"p{i}", "occurrences": [o]} for i, o in enumerate(occ)]
    live = analyze_config(occ, fn, pages=pages)
    return live["M4_status"] == "M4_TRUE"


def main() -> int:
    db = load_db()
    set_db(db)
    fn = closed_fn_for(db)
    L = compile_L(db)
    first = L["FIRST"]
    # historical GPT FIRST had 8; after ATTEND filter may shrink
    hist_expected = {
        3: {"n": 120, "sat_names": [
            ["ascolta", "oggi", "tutto"],
            ["cambia", "oggi", "tutto"],
            ["dentro", "nasce", "quiete"],
            ["dura", "oggi", "tutto"],
            ["nasce", "oggi", "tutto"],
        ]},
        4: {"n": 330, "sat": 0},
        5: {"n": 792, "sat": 0},
    }
    results = {"FIRST": first, "L_closed_n": L["n_closed"], "by_n": {}}
    all_sat = []
    for n in (3, 4, 5):
        multis = list(itertools.combinations_with_replacement(first, n))
        sat = []
        for m in multis:
            if sat_for_multiset(m, fn):
                sat.append(list(m))
        results["by_n"][str(n)] = {
            "n_configs": len(multis),
            "expected_n": hist_expected[n]["n"] if n in hist_expected and len(first) == 8 else None,
            "sat": len(sat),
            "sat_forms": sat,
        }
        all_sat.extend(sat)
    results["total_configs"] = sum(results["by_n"][str(n)]["n_configs"] for n in (3, 4, 5))
    results["historical_note"] = (
        "GPT su K0.3 con FIRST=8: 120/330/792 e 5 SAT. "
        "Dopo correzioni K0.4 i SAT possono cambiare (regressioni legittime)."
    )
    results["theorem_link"] = "docs/DISJOINT_FAMILIES_THEOREM.md"
    (ROOT / "results" / "EXHAUSTIVE_FIRST_017.json").write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "FIRST": first,
        "n3": results["by_n"]["3"]["n_configs"],
        "sat3": results["by_n"]["3"]["sat"],
        "sat3_forms": results["by_n"]["3"]["sat_forms"],
        "n4_sat": results["by_n"]["4"]["sat"],
        "n5_sat": results["by_n"]["5"]["sat"],
        "total": results["total_configs"],
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
