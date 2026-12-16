"""Tentativo capacita oltre N=4: misura limite frozen + ipotesi crescita clique."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mcheck.compat_graph_024 import build_edge, max_cliques_nx, prefix2  # noqa: E402
from mcheck.frozen_union_024 import sat_multiset  # noqa: E402

OUT = ROOT / "results"


def main() -> int:
    data = json.loads((OUT / "FROZEN_L_UNION_024.json").read_text(encoding="utf-8"))
    L = set(data["L"])
    forms = data["forms"]
    # baseline N=5
    n5_sat = 0
    n5_cfg = 0
    for multi in itertools.combinations_with_replacement(forms, 5):
        n5_cfg += 1
        if sat_multiset(multi, L):
            n5_sat += 1
    p2 = prefix2(sorted(L))
    edges, self_ok = build_edge(forms, p2)
    msize, maxes, _ = max_cliques_nx(forms, edges)

    # ipotesi: aggiungere chiusure che collegano un quinto nodo a una clique di 4
    # Solo misura combinatoria; NON aggiunge al motore certificato
    target = maxes[0]
    candidates = [f for f in forms if f not in target]
    hypo_rows = []
    for f in candidates:
        # superfici ipotetiche minime per EDGE con ciascun membro della clique
        hypo = set()
        for a in target:
            # prefissi a,f e f,a + terza forma filler dalla clique
            b = next(x for x in target if x != a)
            hypo.add(f"{a} {f} {b}")
            hypo.add(f"{f} {a} {b}")
        L2 = L | hypo
        p22 = prefix2(sorted(L2))
        e2, _ = build_edge(forms, p22)
        m2, max2, _ = max_cliques_nx(forms, e2)
        # SAT N=5 su un multinsieme = target+[f]
        multi = tuple(sorted(target + [f]))
        sat5 = sat_multiset(multi, L2)
        hypo_rows.append({
            "fifth": f,
            "hypo_surfaces_n": len(hypo),
            "max_clique_after": m2,
            "sat_target_plus_fifth": sat5,
            "note": "ipotetico; richiede legittimazione linguistica prima di accettare",
        })

    # LexDB integrated closed count
    from compose.closed_lex_imp import ablation
    from lexobj.loader_v3 import load_db

    ab = ablation(load_db())

    report = {
        "frozen_max_clique": msize,
        "frozen_self_compatible": len(self_ok),
        "N5_configs": n5_cfg,
        "N5_SAT": n5_sat,
        "capacity_beyond_N4": False,
        "reason": "clique massima 4 e 0 self-compatible su L unione frozen",
        "hypothetical_bridge": hypo_rows,
        "lexdb_imp_closed_n": ab["closed_with_adv_class"],
        "lexdb_ablated_n": ab["closed_ablated_no_adv_class"],
        "product_distance": {
            "target_pages": "100-200",
            "verified_P3_universal_N": 4,
            "gap": "servono grammatiche che aumentino clique/self-compat senza inventare archi",
        },
        "EDITORIALLY_APPROVED": False,
        "G0_G3_FORMALLY_VALIDATED": False,
    }
    (OUT / "CAPACITY_PROBE_024.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "N5_SAT": n5_sat,
        "max_clique": msize,
        "beyond_N4": False,
        "lexdb_closed": ab["closed_with_adv_class"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
