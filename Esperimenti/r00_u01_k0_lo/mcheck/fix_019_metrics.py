"""Correzione metriche 019 + riproduzione conteggi GPT sui multinsiemi."""
from __future__ import annotations

import itertools
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from expansion.closed_imp import TAGS, closed_imp, interpret  # noqa: E402
from mcheck.analyze_k03 import analyze_config, editorial_gate  # noqa: E402
from mcheck.independent_enum_v2 import enumerate_p3  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402


def occs(forms):
    return [{"occ_id": f"o{i}", "form": f} for i, f in enumerate(forms)]


def canonical_core(interp: dict) -> frozenset:
    """Nucleo semantico: senso IMP + set sensi ADV (ordine irrilevante se lecito)."""
    senses = interp["senses"]
    imp = TAGS["forms"][interp["imp"]]["sense"]
    adv = frozenset(s for s in senses if s != imp)
    return frozenset([("IMP", imp), *[( "ADV", a) for a in adv]])


def detail_candidate(forms):
    gated = editorial_gate(closed_imp, 3)
    only3 = only4 = both = 0
    closed_surfaces = set()
    first_closures = []
    formulas = []
    cores = set()
    for perm in itertools.permutations(range(len(forms))):
        seq = [forms[i] for i in perm]
        hits = [k for k in range(1, len(seq) + 1) if gated(seq[:k]) == TRUE]
        for k in hits:
            closed_surfaces.add(" ".join(seq[:k]))
            inter = interpret(seq[:k])
            if inter:
                formulas.append(inter["formula"])
                cores.add(canonical_core(inter))
        if not hits:
            continue
        first = hits[0]
        first_closures.append(first)
        has3 = 3 in hits
        has4 = 4 in hits
        if has3 and has4:
            both += 1
        elif has3:
            only3 += 1
        elif has4:
            only4 += 1
    live = analyze_config(occs(forms), closed_imp, target_surfaces=sorted(closed_surfaces), allow_post_closure=False)
    e = enumerate_p3(occs(forms), gated, 3)
    return {
        "forms": forms,
        "paths": 24,
        "only_close_at_3": only3,
        "close_at_3_and_4": both,
        "only_close_at_4": only4,
        "closed_surfaces_n": len(closed_surfaces),
        "first_closures_n": len(first_closures),
        "formula_strings_n": len(set(formulas)),
        "distinct_sense_cores": len(cores),
        "sense_cores": [
            sorted(([a, b] for a, b in c), key=lambda x: (x[0], x[1]))
            for c in sorted(cores, key=lambda c: tuple(sorted((a, b) for a, b in c)))
        ],
        "M4": e["M4_status"],
        "B": e["B"],
        "M5_EXISTS": live["M5_EXISTS_FURTHER_CLOSURE"],
        "M5_ALL": live["M5_ALL_CONTINUATIONS_RECOVERABLE"],
        "M5_INEVITABLE": live["M5_INEVITABLE_FURTHER_CLOSURE"],
        "M5_detail": {
            "paths_first": live["M5_detail"]["paths_with_first"],
            "paths_second": live["M5_detail"]["paths_with_second"],
        },
    }


def multisets(forms, n):
    """Combinazioni con ripetizione (stelle e barre)."""
    return list(itertools.combinations_with_replacement(forms, n))


def scan_multisets():
    vocab = sorted(TAGS["forms"].keys())
    assert len(vocab) == 10
    out = {}
    total = 0
    for n in (3, 4, 5):
        ms = multisets(vocab, n)
        sat = 0
        for m in ms:
            forms = list(m)
            # occorrenze fisiche distinte anche se forme ripetute
            e = enumerate_p3(occs(forms), editorial_gate(closed_imp, 3), 3)
            if e["M4_status"] == "M4_TRUE":
                sat += 1
        out[str(n)] = {"configs": len(ms), "sat": sat}
        total += len(ms)
    out["total_configs"] = total
    return out


def main() -> int:
    cand = detail_candidate(["respira", "qui", "ora", "piano"])
    multi = scan_multisets()
    # attesi GPT
    ok_m5 = cand["M5_EXISTS"] is True and cand["M5_INEVITABLE"] is False
    ok_dist = (
        cand["only_close_at_3"] == 12
        and cand["close_at_3_and_4"] == 6
        and cand["only_close_at_4"] == 6
        and cand["closed_surfaces_n"] == 30
        and cand["first_closures_n"] == 24
        and cand["formula_strings_n"] == 12
        and cand["distinct_sense_cores"] == 4
    )
    ok_multi = (
        multi["3"]["configs"] == 220 and multi["3"]["sat"] == 44
        and multi["4"]["configs"] == 715 and multi["4"]["sat"] == 24
        and multi["5"]["configs"] == 2002 and multi["5"]["sat"] == 0
        and multi["total_configs"] == 2937
    )
    report = {
        "candidate": cand,
        "multisets_frozen_019": multi,
        "checks": {"m5_exists": ok_m5, "distribution": ok_dist, "gpt_multisets": ok_multi},
        "all_ok": ok_m5 and ok_dist and ok_multi,
    }
    (ROOT / "results" / "METRICS_019_FIXED.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"all_ok": report["all_ok"], "checks": report["checks"], "M5_EXISTS": cand["M5_EXISTS"], "M5_ALL": cand["M5_ALL"], "M5_INEV": cand["M5_INEVITABLE"], "multi": multi}, indent=2))
    return 0 if report["all_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
