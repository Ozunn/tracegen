"""Breakthrough 025: enum L_expand, grafo, SAT oltre N=4, confronto baseline 024."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from expansion.closed_expand_025 import TAGS, closed_expand  # noqa: E402
from mcheck.analyze_k03 import editorial_gate  # noqa: E402
from mcheck.compat_graph_024 import build_edge, max_cliques_nx, prefix2  # noqa: E402
from mcheck.frozen_union_024 import enum_imp_closed, load_k0_closed, sat_multiset  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402

OUT = ROOT / "results"


def forms_by_role() -> dict[str, list[str]]:
    by: dict[str, list[str]] = {}
    for f, info in TAGS["forms"].items():
        for r in info["roles"]:
            by.setdefault(r, []).append(f)
        for r in info["roles"]:
            if r.startswith("ADV_"):
                by.setdefault("ADV", []).append(f)
    for k in list(by):
        by[k] = sorted(set(by[k]))
    return by


def enum_expand_closed() -> set[str]:
    """Enumerazione per regole (no product cieco su tutto il lessico)."""
    gated = editorial_gate(closed_expand, 3)
    by = forms_by_role()
    out: set[str] = set()

    def add(seq: list[str]) -> None:
        if gated(seq) == TRUE:
            out.add(" ".join(seq))

    imps = by.get("IMP", [])
    advs = by.get("ADV", [])
    # R_IMP_2ADV / positions
    for imp in imps:
        for a, b in itertools.permutations(advs, 2):
            if a == b:
                continue
            ta = next(r for r in TAGS["forms"][a]["roles"] if r.startswith("ADV_"))
            tb = next(r for r in TAGS["forms"][b]["roles"] if r.startswith("ADV_"))
            if ta == tb:
                continue
            for seq in ([imp, a, b], [a, imp, b], [a, b, imp]):
                add(seq)
    # R_IMP_3ADV
    for imp in imps:
        for a, b, c in itertools.permutations(advs, 3):
            types = []
            ok = True
            for x in (a, b, c):
                t = next(r for r in TAGS["forms"][x]["roles"] if r.startswith("ADV_"))
                if t in types:
                    ok = False
                    break
                types.append(t)
            if not ok:
                continue
            add([imp, a, b, c])
            add([a, b, c, imp])
    # dup
    for adv in advs:
        roles = TAGS["forms"][adv]["roles"]
        if not any(r in {"ADV_MANNER", "ADV_TEMP"} for r in roles):
            continue
        for imp in imps:
            add([adv, adv, imp])
            add([imp, adv, adv])
    # nom circ
    timeish = []
    for key in ("ADV_TEMP", "ADV_DAY", "ADV_ASPECT", "ADV_FREQ"):
        timeish.extend(by.get(key, []))
    timeish = sorted(set(timeish))
    for nabs in by.get("N_ABS", []):
        for loc in by.get("ADV_LOC", []):
            for tform in timeish:
                trole = next(r for r in TAGS["forms"][tform]["roles"] if r.startswith("ADV_"))
                for pat in TAGS["rules"]["R_NOM_CIRC"]["positions_licensed"]:
                    if "ADV_LOC" not in pat or "N_ABS" not in pat:
                        continue
                    # pat usa un ruolo temporale specifico
                    troles = [p for p in pat if p not in {"N_ABS", "ADV_LOC"}]
                    if len(troles) != 1 or troles[0] != trole:
                        continue
                    slot = {"N_ABS": nabs, "ADV_LOC": loc, trole: tform}
                    add([slot[p] for p in pat])
    # N IMP ADV
    for nabs in by.get("N_ABS", []):
        for imp in imps:
            for adv in advs:
                for seq in itertools.permutations([nabs, imp, adv], 3):
                    add(list(seq))
    # MOD INF ADV
    for mod in by.get("MOD", []):
        for inf in by.get("INF", []):
            for adv in advs:
                for seq in itertools.permutations([mod, inf, adv], 3):
                    add(list(seq))
    # IMP senza N
    for imp in imps:
        for prep in by.get("PREP_NEG", []):
            for nabs in by.get("N_ABS", []):
                add([imp, prep, nabs])
    # V1 N ADV
    for v1 in by.get("V1", []):
        for nabs in by.get("N_ABS", []):
            for adv in advs:
                for seq in itertools.permutations([v1, nabs, adv], 3):
                    add(list(seq))
    return out


def main() -> int:
    OUT.mkdir(exist_ok=True)
    k0 = load_k0_closed()
    imp = enum_imp_closed()
    exp = enum_expand_closed()
    # L_research = K0 U expand (expand gia' contiene 019 esteso)
    L = k0 | exp
    forms = sorted({w for s in L for w in s.split()})
    p2 = prefix2(sorted(L))
    edges, self_ok = build_edge(forms, p2)
    msize, maxes, _ = max_cliques_nx(forms, edges)

    baseline = {
        "forms": 14,
        "closed": 576,
        "max_clique": 4,
        "self": 0,
        "N5_SAT": 0,
    }

    sat_rows = []
    # N piccoli su hub = clique massima (non tutte le C(n+k) se n grande)
    hub = maxes[0] if maxes else forms[: min(8, len(forms))]
    # test SAT su hub allargato: hub + top degree outsiders
    adj = {f: set() for f in forms}
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    outsiders = sorted(
        (f for f in forms if f not in hub),
        key=lambda f: -len(adj[f] & set(hub)),
    )
    probe_forms = list(hub)
    for f in outsiders:
        if len(probe_forms) >= 10:
            break
        probe_forms.append(f)

    for n in range(3, min(9, len(probe_forms) + 1)):
        cfgs = 0
        sats = 0
        examples = []
        for multi in itertools.combinations_with_replacement(sorted(probe_forms), n):
            # limita: solo multiset con supporto <= distinct hub+out
            cfgs += 1
            if sat_multiset(multi, L):
                sats += 1
                if len(examples) < 8:
                    examples.append(list(multi))
        sat_rows.append({
            "N": n,
            "probe_forms": probe_forms,
            "configs": cfgs,
            "SAT": sats,
            "examples_sat": examples,
        })

    # enum completa multiset su SOLO la clique massima (prova dura oltre 4)
    clique_sat = []
    if msize >= 5:
        for n in range(5, msize + 1):
            for multi in itertools.combinations(sorted(hub), n):
                ok = sat_multiset(multi, L)
                clique_sat.append({"forms": list(multi), "SAT": ok})
    elif maxes:
        # anche se clique=4, prova N=5 con 1 self-compat se esiste
        pass

    # self-compat => prova inventario con ripetizioni
    rep_sat = []
    for f in sorted(self_ok):
        # 5 occorrenze: 2 di f + 3 da una clique di 4 se f in clique
        for cl in maxes[:3]:
            if f not in cl:
                continue
            others = [x for x in cl if x != f]
            multi = tuple(sorted([f, f] + others[:3]))
            if len(multi) >= 5:
                rep_sat.append({
                    "multi": list(multi),
                    "SAT": sat_multiset(multi, L),
                    "note": "usa self-compatible",
                })

    # stima scala libro: se esiste SAT N>=6 su forme distinte o miste
    best_n = 0
    for row in sat_rows:
        if row["SAT"] > 0:
            best_n = max(best_n, row["N"])
    for row in clique_sat:
        if row["SAT"]:
            best_n = max(best_n, len(row["forms"]))
    for row in rep_sat:
        if row["SAT"]:
            best_n = max(best_n, len(row["multi"]))

    # densita sperimentale: occ/page ~2.5 come P1 storico → pagine ≈ occ / 2.5
    # per libro universale occ >= best_n (minimo) ma prodotto vuole 100-200 pagine diverse
    # se best_n>=8 e mixed pages, stima "feasibility corridor"
    pages_at_d25 = None
    if best_n >= 5:
        # con ripetizioni guidate da self-compat e clique, inventario stampabile puo crescere
        # stima conservativa: occ = best_n * 3 (tre blocchi tematici) se self o mixed
        occ_est = best_n * (4 if self_ok else 2)
        pages_at_d25 = round(occ_est / 2.5, 1)

    breakthrough = (
        msize > baseline["max_clique"]
        or len(self_ok) > baseline["self"]
        or any(r["N"] >= 5 and r["SAT"] > 0 for r in sat_rows)
        or any(r.get("SAT") for r in clique_sat)
        or any(r.get("SAT") for r in rep_sat)
    )

    report = {
        "kind": "RESEARCH_EXPAND_025_NOT_EDITORIAL_LOCK",
        "baseline_024": baseline,
        "k0_closed": len(k0),
        "expand_closed": len(exp),
        "imp019_closed": len(imp),
        "union_research_closed": len(L),
        "overlap_k0_expand": len(k0 & exp),
        "forms_n": len(forms),
        "forms": forms,
        "prefix2_n": len(p2),
        "edges_n": len(edges),
        "max_clique": msize,
        "max_cliques_n": len(maxes),
        "max_cliques_sample": maxes[:12],
        "self_compatible_n": len(self_ok),
        "self_compatible": sorted(self_ok),
        "sat_on_probe": sat_rows,
        "clique_sat": clique_sat,
        "repetition_sat": rep_sat,
        "best_verified_N": best_n,
        "pages_estimate_d2_5": pages_at_d25,
        "breakthrough_vs_024": breakthrough,
        "delta": {
            "clique": msize - baseline["max_clique"],
            "self": len(self_ok) - baseline["self"],
            "closed": len(L) - baseline["closed"],
            "forms": len(forms) - baseline["forms"],
        },
        "sample_surfaces": sorted(exp)[:40],
        "G0_G3_FORMALLY_VALIDATED": False,
        "EDITORIALLY_APPROVED": False,
        "claim": (
            "si puo superare N=4 sul linguaggio di ricerca 025"
            if breakthrough
            else "025 non ancora breakthrough"
        ),
    }
    (OUT / "CAPACITY_BREAKTHROUGH_025.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (OUT / "L_EXPAND_025.json").write_text(
        json.dumps({"L": sorted(L), "forms": forms, "expand_only": sorted(exp - k0)}, indent=2, ensure_ascii=False)
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "breakthrough": breakthrough,
        "forms": len(forms),
        "closed": len(L),
        "max_clique": msize,
        "self": sorted(self_ok),
        "best_N": best_n,
        "delta_clique": msize - 4,
        "expand_closed": len(exp),
    }, indent=2))
    return 0 if breakthrough else 1


if __name__ == "__main__":
    raise SystemExit(main())
