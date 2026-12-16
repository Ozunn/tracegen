"""Grafo EDGE da PREFIX2(L); clique max; 0 self-compatible. Condizioni necessarie P3."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

OUT = ROOT / "results"


def prefix2(L: list[str]) -> set[tuple[str, str]]:
    out: set[tuple[str, str]] = set()
    for s in L:
        parts = s.split()
        if len(parts) >= 2:
            out.add((parts[0], parts[1]))
    return out


def build_edge(forms: list[str], p2: set[tuple[str, str]]) -> tuple[set[tuple[str, str]], set[str]]:
    edges: set[tuple[str, str]] = set()
    self_ok: set[str] = set()
    for a, b in itertools.combinations(forms, 2):
        if (a, b) in p2 and (b, a) in p2:
            edges.add((a, b) if a < b else (b, a))
    for a in forms:
        if (a, a) in p2:
            self_ok.add(a)
    return edges, self_ok


def max_cliques_nx(forms: list[str], edges: set[tuple[str, str]]):
    import networkx as nx

    g = nx.Graph()
    g.add_nodes_from(forms)
    g.add_edges_from(edges)
    cliques = [sorted(c) for c in nx.find_cliques(g) if len(c) >= 2]
    if not cliques:
        return 0, [], g
    m = max(len(c) for c in cliques)
    maxes = [c for c in cliques if len(c) == m]
    return m, sorted(maxes), g


def diagnose_conflicts(forms: list[str], p2: set[tuple[str, str]], edges: set[tuple[str, str]]) -> list[dict]:
    rows = []
    for a, b in itertools.combinations(forms, 2):
        ab = (a, b) in p2
        ba = (b, a) in p2
        if ab and ba:
            continue
        rows.append({
            "pair": [a, b],
            "ab_in_PREFIX2": ab,
            "ba_in_PREFIX2": ba,
            "edge": False,
            "family_hint": "missing_bidirectional_prefix2",
        })
    return rows


def main() -> int:
    Lp = OUT / "FROZEN_L_UNION_024.json"
    if not Lp.exists():
        from mcheck.frozen_union_024 import main as build_union  # noqa: WPS
        build_union()
    data = json.loads(Lp.read_text(encoding="utf-8"))
    L = data["L"]
    forms = data["forms"]
    p2 = prefix2(L)
    edges, self_ok = build_edge(forms, p2)
    n_pairs = len(list(itertools.combinations(forms, 2)))
    n_compat = len(edges)
    n_incompat = n_pairs - n_compat
    msize, maxes, g = max_cliques_nx(forms, edges)
    conflicts = diagnose_conflicts(forms, p2, edges)

    # N<=4: nessuna clique di 5 ⇒ nessuna selezione di 5 forme distinte
    # e' universalmente P3-valida rispetto a L (condizione necessaria)
    theorem = {
        "statement": "In P3, forme distinte di un libro universalmente valido devono formare clique EDGE",
        "self": "Se non self-compatible, al piu' una copia stampabile in libro universalmente valido",
        "necessary_not_sufficient": True,
        "relative_to_H": "qui L e' unione frozen completa (controllo), non incompleta entro H",
        "N_le_4": msize <= 4,
        "proof_sketch": (
            f"clique massima = {msize}; nessuna clique di 5 ⇒ impossibile N=5 forme "
            "distinte tutte mutualmente EDGE-compatibili ⇒ nessun libro P3 universale "
            "con 5 forme distinte su questo L (necessario)."
        ),
    }

    report = {
        "forms_n": len(forms),
        "prefix2_n": len(p2),
        "distinct_pairs": n_pairs,
        "compatible_bidirectional": n_compat,
        "incompatible": n_incompat,
        "self_compatible_n": len(self_ok),
        "self_compatible": sorted(self_ok),
        "max_clique": msize,
        "max_cliques_n": len(maxes),
        "max_cliques": maxes,
        "gpt_expected": {
            "pairs": 91,
            "compat": 44,
            "incompat": 47,
            "self": 0,
            "max_clique": 4,
            "max_cliques_n": 24,
        },
        "gpt_match": (
            n_pairs == 91
            and n_compat == 44
            and n_incompat == 47
            and len(self_ok) == 0
            and msize == 4
            and len(maxes) == 24
        ),
        "theorem_clique_necessary": theorem,
        "conflict_sample": conflicts[:20],
        "conflict_n": len(conflicts),
        "note": "clique non implica automaticamente libro valido",
    }
    (OUT / "COMPAT_GRAPH_024.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    # evergreen draft fragment
    eg = ROOT / "docs" if (ROOT / "docs").exists() else ROOT
    print(json.dumps({
        "gpt_match": report["gpt_match"],
        "pairs": n_pairs,
        "compat": n_compat,
        "incompat": n_incompat,
        "self": len(self_ok),
        "max_clique": msize,
        "max_cliques_n": len(maxes),
        "N_le_4": theorem["N_le_4"],
    }, indent=2))
    return 0 if report["gpt_match"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
