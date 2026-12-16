"""Ottimizzazione hub lessicale: max clique NetworkX + filtro SAT + score Pareto."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from expansion.closed_expand_025 import TAGS  # noqa: E402
from mcheck.compat_graph_024 import build_edge, max_cliques_nx, prefix2  # noqa: E402
from mcheck.frozen_union_024 import sat_multiset  # noqa: E402
from mcheck.prove_scale_025 import build_L  # noqa: E402

OUT = ROOT / "results"


def form_features(f: str) -> dict:
    roles = TAGS["forms"].get(f, {}).get("roles") or []
    return {
        "form": f,
        "roles": roles,
        "is_imp": "IMP" in roles,
        "is_adv": any(r.startswith("ADV_") for r in roles),
        "is_n": "N_ABS" in roles,
        "is_mod": "MOD" in roles,
        "sense": (TAGS["forms"].get(f) or {}).get("sense"),
        "register": (TAGS["forms"].get(f) or {}).get("register"),
    }


def score_block(block: list[str], adj: dict[str, set[str]], self_ok: set[str]) -> dict:
    # Pareto grezzo: capacita (N), connettivita media, diversita ruoli, self, profondita (N/IMP/MOD)
    n = len(block)
    conn = []
    for a in block:
        conn.append(len(adj[a] & set(block)))
    roles = set()
    depth = 0
    for f in block:
        feat = form_features(f)
        roles.update(feat["roles"])
        if feat["is_n"] or feat["is_mod"] or feat["sense"] in {"MAYBE", "QUIET", "SILENCE", "PATIENCE"}:
            depth += 1
    self_n = len(set(block) & self_ok)
    return {
        "N": n,
        "mean_degree_in_block": round(sum(conn) / max(n, 1), 3),
        "role_diversity": len(roles),
        "self_compatible_in_block": self_n,
        "depth_proxy": depth,
        "pareto_key": (n, depth, len(roles), self_n, round(sum(conn) / max(n, 1), 3)),
    }


def main() -> int:
    L, forms = build_L()
    p2 = prefix2(sorted(L))
    edges, self_ok = build_edge(forms, p2)
    msize, maxes, _ = max_cliques_nx(forms, edges)
    adj = {f: set() for f in forms}
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)

    ranked = []
    seen = set()
    for cl in maxes:
        for n in (6, 5, 7):
            if len(cl) < n:
                continue
            for comb in itertools.combinations(sorted(cl), n):
                key = tuple(sorted(comb))
                if key in seen:
                    continue
                seen.add(key)
                if not sat_multiset(key, L):
                    continue
                sc = score_block(list(key), adj, set(self_ok))
                ranked.append({"block": list(key), **sc})
        if len(ranked) > 200:
            break

    ranked.sort(key=lambda r: r["pareto_key"], reverse=True)
    # fronte di Pareto semplificato
    front = []
    for r in ranked:
        dominated = False
        for f in front:
            if (
                f["N"] >= r["N"]
                and f["depth_proxy"] >= r["depth_proxy"]
                and f["role_diversity"] >= r["role_diversity"]
                and f["self_compatible_in_block"] >= r["self_compatible_in_block"]
                and f["mean_degree_in_block"] >= r["mean_degree_in_block"]
                and (
                    f["N"] > r["N"]
                    or f["depth_proxy"] > r["depth_proxy"]
                    or f["role_diversity"] > r["role_diversity"]
                    or f["self_compatible_in_block"] > r["self_compatible_in_block"]
                    or f["mean_degree_in_block"] > r["mean_degree_in_block"]
                )
            ):
                dominated = True
                break
        if not dominated:
            front = [
                f
                for f in front
                if not (
                    r["N"] >= f["N"]
                    and r["depth_proxy"] >= f["depth_proxy"]
                    and r["role_diversity"] >= f["role_diversity"]
                    and r["self_compatible_in_block"] >= f["self_compatible_in_block"]
                    and r["mean_degree_in_block"] >= f["mean_degree_in_block"]
                    and (
                        r["N"] > f["N"]
                        or r["depth_proxy"] > f["depth_proxy"]
                        or r["role_diversity"] > f["role_diversity"]
                        or r["self_compatible_in_block"] > f["self_compatible_in_block"]
                        or r["mean_degree_in_block"] > f["mean_degree_in_block"]
                    )
                )
            ]
            front.append(r)

    report = {
        "method": "NetworkX_max_clique + SAT_filter + Pareto_hub",
        "max_clique": msize,
        "self_compatible": sorted(self_ok),
        "sat_blocks_ranked_n": len(ranked),
        "pareto_front_n": len(front),
        "pareto_front": front[:30],
        "top10": ranked[:10],
        "features_sample": [form_features(f) for f in forms[:12]],
        "EDITORIALLY_APPROVED": False,
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "HUB_OPTIMIZE_026.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "sat_blocks": len(ranked),
        "pareto": len(front),
        "top": ranked[:3],
    }, indent=2, ensure_ascii=False))
    return 0 if ranked else 1


if __name__ == "__main__":
    raise SystemExit(main())
