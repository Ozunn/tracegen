"""CEGIS capacita: cerca sottoinsiemi SAT; dal controesempio guida riparazioni di L."""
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
from mcheck.frozen_union_024 import sat_multiset  # noqa: E402
from mcheck.mdd_trace import ClosureMDD  # noqa: E402
from mcheck.prove_scale_025 import build_L  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402

OUT = ROOT / "results"


def failing_perm(multi: tuple[str, ...], L: set[str]) -> tuple[str, ...] | None:
    for perm in itertools.permutations(multi):
        ok = False
        for k in range(3, len(perm) + 1):
            if " ".join(perm[:k]) in L:
                ok = True
                break
        if not ok:
            return perm
    return None


def diagnose_cex(perm: tuple[str, ...], gated) -> dict:
    rows = []
    for k in range(3, len(perm) + 1):
        seq = list(perm[:k])
        rows.append({"k": k, "seq": seq, "closed": gated(seq) == TRUE})
    # tipizzazione
    types = []
    for f in perm:
        roles = TAGS["forms"].get(f, {}).get("roles") or []
        types.append(roles)
    return {
        "perm": list(perm),
        "prefix_status": rows,
        "roles": types,
        "hint": (
            "serve chiusura su prefisso con tipi ADV ripetuti o trail-IMP piu lungo"
            if any(not r["closed"] for r in rows)
            else "ok"
        ),
    }


def search_sat_blocks(L: set[str], forms: list[str], target_n: int = 6, max_blocks: int = 12) -> dict:
    p2 = prefix2(sorted(L))
    edges, self_ok = build_edge(forms, p2)
    msize, maxes, _ = max_cliques_nx(forms, edges)
    gated = editorial_gate(closed_expand, 3)

    found = []
    cex_log = []
    # 1) prova clique massime e sottoclique
    tried = set()
    for cl in maxes:
        for n in range(min(len(cl), target_n + 2), 4, -1):
            for comb in itertools.combinations(sorted(cl), n):
                key = tuple(sorted(comb))
                if key in tried:
                    continue
                tried.add(key)
                if sat_multiset(key, L):
                    found.append(list(key))
                    if len(found) >= max_blocks:
                        break
                else:
                    fp = failing_perm(key, L)
                    if fp and len(cex_log) < 30:
                        cex_log.append(diagnose_cex(fp, gated))
            if len(found) >= max_blocks:
                break
        if len(found) >= max_blocks:
            break

    # 2) CEGIS-lite riparazione superfici: per ogni cex, aggiungi trail se manca in L
    repairs = []
    L2 = set(L)
    for cex in cex_log[:15]:
        perm = cex["perm"]
        # se termina con IMP e prefissi ADV-only, assicurati trail in L2
        from expansion.closed_expand_025 import _is_imp, _is_adv  # noqa: WPS

        if _is_imp(perm[-1]) and all(_is_adv(x) for x in perm[:-1]):
            surf = " ".join(perm)
            if gated(list(perm)) == TRUE and surf not in L2:
                L2.add(surf)
                repairs.append({"added": surf, "reason": "trail_imp_cex"})
        # riduplicazione se due uguali consecutive possibili
    # rivaluta blocchi target_n su L2
    found2 = []
    for cl in maxes[:40]:
        if len(cl) < target_n:
            continue
        for comb in itertools.combinations(sorted(cl), target_n):
            key = tuple(sorted(comb))
            if sat_multiset(key, L2):
                found2.append(list(key))
                if len(found2) >= max_blocks:
                    break
        if len(found2) >= max_blocks:
            break

    # MDD stats su miglior blocco
    mdd_stats = None
    best = (found2 or found)
    if best:
        hub = best[0]
        mdd = ClosureMDD(hub, gated, 3, TRUE)
        seqs = mdd.accepting_sequences(2000)
        mdd_stats = {**mdd.stats(), "accepting_sequences_n": len(seqs), "hub": hub}

    return {
        "max_clique": msize,
        "self_compatible": sorted(self_ok),
        "blocks_sat_L": found,
        "blocks_sat_L_repaired": found2,
        "blocks_n": len(found2) if found2 else len(found),
        "repairs_n": len(repairs),
        "repairs_sample": repairs[:20],
        "cex_sample": cex_log[:10],
        "mdd": mdd_stats,
        "L_n": len(L),
        "L2_n": len(L2),
        "method": "CEGIS+clique+MDD",
    }


def main() -> int:
    L, forms = build_L()
    report = search_sat_blocks(L, forms, target_n=6, max_blocks=20)
    # prova anche N=7
    n7 = search_sat_blocks(L, forms, target_n=7, max_blocks=8)
    report["N7"] = {
        "blocks_n": n7["blocks_n"],
        "sample": (n7["blocks_sat_L_repaired"] or n7["blocks_sat_L"])[:5],
    }
    report["success_ge6"] = report["blocks_n"] >= 3
    report["EDITORIALLY_APPROVED"] = False
    OUT.mkdir(exist_ok=True)
    (OUT / "CEGIS_CAPACITY_026.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    # salva L eventualmente riparato non serve file enorme: solo meta
    print(json.dumps({
        "blocks6": report["blocks_n"],
        "repairs": report["repairs_n"],
        "mdd": report.get("mdd"),
        "N7_blocks": report["N7"]["blocks_n"],
        "sample6": (report["blocks_sat_L_repaired"] or report["blocks_sat_L"])[:4],
    }, indent=2, ensure_ascii=False))
    return 0 if report["success_ge6"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
