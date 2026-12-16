"""Source-driven K0.4: da Concept Library / sensi, non lista hardcoded di tre ID."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from compose.closed_k03 import closed_fn_for, set_db  # noqa: E402
from compose.engine_k03 import analyze_sequence, compile_L  # noqa: E402
from lexobj.loader_v3 import load_db  # noqa: E402
from mcheck.analyze_k03 import analyze_config  # noqa: E402


def main() -> int:
    db = load_db()
    set_db(db)
    fn = closed_fn_for(db)
    L = compile_L(db)
    # semantic requirements from SOURCE_SPAN
    span = json.loads((ROOT / "results" / "SOURCE_SPAN_S08.json").read_text(encoding="utf-8"))
    req = {
        "predicate": "ARISE",
        "subject_sort": "ABSTRACT_STATE",
        "loc_sort": "MENTAL_INTERIOR",
        "formal": span["EDITORIAL_REFORMULATION"]["formal"],
    }
    # find senses
    arise = [s for s in db.senses.values() if s.get("predicate") == "ARISE"]
    quiet = [s for s in db.senses.values() if s.get("predicate") == "QUIET"]
    inside = [s for s in db.senses.values() if s.get("predicate") == "INSIDE"]
    # forms via readings pointing to those senses
    def forms_for_sense(sid, role):
        out = []
        for r in db.readings.values():
            if r.get("status") != "TESTED_IN_DOMAIN":
                continue
            if sid not in (r.get("sense_ids") or []):
                continue
            form = db.forms[r["form_id"]]["surface"]
            out.append(form)
        return sorted(set(out))

    v_forms = forms_for_sense("ARISE", "V")
    n_forms = forms_for_sense("QUIET", "N")
    a_forms = forms_for_sense("INSIDE", "A")
    candidates = []
    for v, n, a in itertools.product(v_forms, n_forms, a_forms):
        multi = [n, v, a]
        occ = [{"occ_id": f"o{i}", "form": f} for i, f in enumerate(multi)]
        pages = [{"page_id": f"p{i}", "occurrences": [o]} for i, o in enumerate(occ)]
        live = analyze_config(occ, fn, pages=pages)
        perms = { " ".join(p): analyze_sequence(db, list(p)).get("status") for p in itertools.permutations(multi) }
        n_pass = sum(1 for s in perms.values() if s == "PASS_IN_DOMAIN")
        score = (1 if live["M4_status"] == "M4_TRUE" else 0, n_pass, -abs((live.get("B") or 99) - 3))
        candidates.append({
            "forms": multi,
            "M4_status": live["M4_status"],
            "B": live["B"],
            "B_kind": live["B_kind"],
            "n_pass": n_pass,
            "perms": perms,
            "score": score,
            "formula_sample": analyze_sequence(db, multi).get("formula"),
        })
    candidates.sort(key=lambda c: c["score"], reverse=True)
    best = candidates[0] if candidates else None
    # also score all L_CLOSED triples as alternate inventory search
    closed_sat = []
    for s in L["L_CLOSED"]:
        forms = s.split()
        # unique forms only for multiset nucleus
        if len(forms) != len(set(forms)):
            continue
        occ = [{"occ_id": f"o{i}", "form": f} for i, f in enumerate(forms)]
        pages = [{"page_id": f"p{i}", "occurrences": [o]} for i, o in enumerate(occ)]
        live = analyze_config(occ, fn, pages=pages)
        if live["M4_status"] == "M4_TRUE":
            closed_sat.append({"forms": forms, "B": live["B"], "construction": analyze_sequence(db, forms).get("construction")})
    # unique by frozenset
    uniq = {}
    for c in closed_sat:
        uniq[frozenset(c["forms"])] = c

    report = {
        "requirements": req,
        "sense_forms": {"ARISE": v_forms, "QUIET": n_forms, "INSIDE": a_forms},
        "derived_candidates": candidates,
        "best": best,
        "all_M4_triples_from_L": list(uniq.values()),
        "method": "sense_requirements -> forms -> multisets -> verify perms/M4",
    }
    (ROOT / "results" / "SOURCE_DRIVEN_017.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "best": best and best["forms"],
        "M4": best and best["M4_status"],
        "n_M4_triples": len(uniq),
        "triples": [c["forms"] for c in uniq.values()],
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
