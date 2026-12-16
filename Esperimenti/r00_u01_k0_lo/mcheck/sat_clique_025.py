"""Verifica SAT esatta su clique candidate (oltre N=4) + ripetizioni self-compat."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from expansion.closed_expand_025 import closed_expand  # noqa: E402
from mcheck.analyze_k03 import editorial_gate  # noqa: E402
from mcheck.capacity_breakthrough_025 import enum_expand_closed  # noqa: E402
from mcheck.compat_graph_024 import build_edge, max_cliques_nx, prefix2  # noqa: E402
from mcheck.frozen_union_024 import load_k0_closed, sat_multiset  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402

OUT = ROOT / "results"


def main() -> int:
    # ricalcola L con predicao aggiornato
    k0 = load_k0_closed()
    exp = enum_expand_closed()
    # aggiungi len5 trail-imp non coperto dall enum per-regola precedente
    gated = editorial_gate(closed_expand, 3)
    from expansion.closed_expand_025 import TAGS

    imps = [f for f, i in TAGS["forms"].items() if "IMP" in i["roles"]]
    advs = [f for f, i in TAGS["forms"].items() if any(r.startswith("ADV_") for r in i["roles"])]
    extra = set()
    for imp in imps:
        for comb in itertools.permutations(advs, 4):
            types = []
            for x in comb:
                t = next(r for r in TAGS["forms"][x]["roles"] if r.startswith("ADV_"))
                types.append(t)
            if len(set(types)) < 3:
                continue
            seq = list(comb) + [imp]
            if gated(seq) == TRUE:
                extra.add(" ".join(seq))
    L = k0 | exp | extra
    forms = sorted({w for s in L for w in s.split()})
    p2 = prefix2(sorted(L))
    edges, self_ok = build_edge(forms, p2)
    msize, maxes, _ = max_cliques_nx(forms, edges)

    candidates = [
        ["ascolta", "ancora", "dentro", "forse", "piano"],
        ["ascolta", "ancora", "dentro", "forse", "lento"],
        ["osserva", "ancora", "qui", "forse", "piano"],
        ["ascolta", "quiete", "dentro", "forse", "piano"],
        ["ascolta", "ancora", "dentro", "forse", "piano", "sempre"],
        ["respira", "qui", "ora", "piano", "forse"],
    ]
    # aggiungi sottoclique dalle max clique
    for cl in maxes[:20]:
        if len(cl) >= 5:
            candidates.append(cl[:5])
            candidates.append(cl[:6] if len(cl) >= 6 else cl)

    rows = []
    seen = set()
    for cand in candidates:
        key = tuple(sorted(cand))
        if key in seen:
            continue
        seen.add(key)
        ok = sat_multiset(tuple(sorted(cand)), L)
        rows.append({"forms": list(key), "N": len(key), "SAT": ok, "is_clique": all(
            (a, b) in edges or (b, a) in edges or a == b
            for a, b in itertools.combinations(key, 2)
        ) and all(
            ((a, b) if a < b else (b, a)) in edges for a, b in itertools.combinations(key, 2)
        )})

    sat5 = [r for r in rows if r["N"] >= 5 and r["SAT"]]
    # ripetizioni: 2x piano + 4 da clique
    rep_rows = []
    if self_ok:
        base = ["ascolta", "ancora", "dentro", "forse", "piano"]
        if set(base).issubset(forms):
            multi = tuple(sorted(base + ["piano"]))  # N=6 with duplicate piano
            rep_rows.append({"multi": list(multi), "SAT": sat_multiset(multi, L)})
            multi5 = tuple(sorted(["ascolta", "dentro", "forse", "piano", "piano"]))
            rep_rows.append({"multi": list(multi5), "SAT": sat_multiset(multi5, L)})

    report = {
        "L_n": len(L),
        "extra_len5": len(extra),
        "max_clique": msize,
        "self_compatible": sorted(self_ok),
        "candidates_tested": len(rows),
        "SAT_ge5": sat5,
        "SAT_ge5_n": len(sat5),
        "all_candidate_rows": rows,
        "repetition": rep_rows,
        "breakthrough_N5": len(sat5) > 0 or any(r.get("SAT") for r in rep_rows),
        "sample_len5": sorted(extra)[:15],
        "EDITORIALLY_APPROVED": False,
    }
    (OUT / "SAT_CLIQUE_025.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / "L_EXPAND_025.json").write_text(
        json.dumps({"L": sorted(L), "forms": forms}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "L_n": len(L),
        "extra_len5": len(extra),
        "max_clique": msize,
        "SAT_ge5_n": len(sat5),
        "breakthrough_N5": report["breakthrough_N5"],
        "examples": sat5[:5],
        "rep": rep_rows,
    }, indent=2, ensure_ascii=False))
    return 0 if report["breakthrough_N5"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
