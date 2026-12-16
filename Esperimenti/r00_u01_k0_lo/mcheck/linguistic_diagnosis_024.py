"""Diagnosi inversa: conflitti EDGE → proprieta linguistiche mancanti (non inventare archi)."""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from expansion.closed_imp import TAGS  # noqa: E402

OUT = ROOT / "results"


def roles(form: str) -> set[str]:
    info = TAGS["forms"].get(form) or {}
    return set(info.get("roles") or [])


def family_of(form: str) -> str:
    r = roles(form)
    if "IMP" in r:
        return "IMP"
    if any(x.startswith("ADV_") for x in r):
        return "ADV"
    # forme solo K0
    if form in {"nasce", "dura"}:
        return "V1_K0"
    if form in {"quiete", "tutto"}:
        return "N_K0"
    if form in {"oggi", "dentro"}:
        return "ADV_OR_K0"
    return "OTHER"


def main() -> int:
    g = json.loads((OUT / "COMPAT_GRAPH_024.json").read_text(encoding="utf-8"))
    L = json.loads((OUT / "FROZEN_L_UNION_024.json").read_text(encoding="utf-8"))["L"]
    forms = json.loads((OUT / "FROZEN_L_UNION_024.json").read_text(encoding="utf-8"))["forms"]
    p2 = set()
    for s in L:
        parts = s.split()
        if len(parts) >= 2:
            p2.add((parts[0], parts[1]))
    rows = []
    for i, a in enumerate(forms):
        for b in forms[i + 1 :]:
            ab = (a, b) in p2
            ba = (b, a) in p2
            if ab and ba:
                continue
            fa, fb = family_of(a), family_of(b)
            key = f"{fa}|{fb}" if fa <= fb else f"{fb}|{fa}"
            reason = []
            if not ab and not ba:
                reason.append("nessun prefisso bidirezionale: le due forme non aprono mai una chiusura in L")
            elif ab and not ba:
                reason.append(f"solo {a}->{b} in PREFIX2; manca {b}->{a}")
            elif ba and not ab:
                reason.append(f"solo {b}->{a} in PREFIX2; manca {a}->{b}")
            # obblighi grammaticali tipici
            if fa == "IMP" and fb == "IMP":
                obligation = "due imperativi: regole R_IMP_* richiedono esattamente 1 IMP"
                construction = "non aggiungere 2 IMP; valutare enunciato nominale o coordinazione (vietata se invisibile)"
            elif "ADV" in fa and "ADV" in fb:
                obligation = "due avverbi: senza IMP non chiudono in 019; tipi ADV devono essere distinti se con IMP"
                construction = "servirebbe predicato (IMP/V) o enunciato nominale legittimato"
            elif {fa, fb} == {"N_K0", "ADV"} or "N_K0" in {fa, fb}:
                obligation = "nome K0 + ADV: chiusure K0 usano pattern N/V/ADV diversi da IMP+ADV"
                construction = "integrare pattern nominali/predicativi in LexDB senza inventare letture"
            else:
                obligation = "prefisso non ammesso dall unione frozen attuale"
                construction = "valutare famiglia linguistica mirata solo se Treccani/Evergreen legittima"
            rows.append({
                "pair": [a, b],
                "categories": [fa, fb],
                "family_key": key,
                "ab": ab,
                "ba": ba,
                "grammatical_obligation": obligation,
                "candidate_construction": construction,
                "reason": "; ".join(reason),
                "invent_edge": False,
                "math_consequence": "impedisce EDGE e quindi clique P3 universale",
            })
    by_fam = Counter(r["family_key"] for r in rows)
    # clique growth: per ogni clique max, forme fuori con grado verso la clique
    maxes = g["max_cliques"]
    growth = []
    edge_set = set()
    # rebuild edges from report max + conflicts
    from mcheck.compat_graph_024 import build_edge, prefix2  # noqa: WPS

    p2s = prefix2(L)
    edges, _ = build_edge(forms, p2s)
    adj = {f: set() for f in forms}
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    for cl in maxes[:5]:
        outside = [f for f in forms if f not in cl]
        scored = sorted(
            ((f, len(adj[f] & set(cl))) for f in outside),
            key=lambda x: -x[1],
        )
        growth.append({"clique": cl, "nearest": scored[:5]})

    report = {
        "conflicts_n": len(rows),
        "by_family": dict(by_fam.most_common()),
        "self_compatible": g["self_compatible_n"],
        "self_note": "0 self-compatible ⇒ niente due copie della stessa forma in libro P3 universale",
        "max_clique": g["max_clique"],
        "growth_hints": growth,
        "families_to_study": [
            {"id": "A_nominal", "why": "N_K0 isolati da ADV/IMP; Treccani enunciati nominali"},
            {"id": "E_modal", "why": "pensieri AUTH-01 POSSIBLE(CHANGE) richiedono modalita"},
            {"id": "G_negation", "why": "AUTH-03 NOT(HURRY) non rappresentabile"},
            {"id": "H_multifunction", "why": "cambia gia multifunzione; serve wiring LexDB non lex_tags duplicato"},
        ],
        "samples": rows[:25],
        "policy": "matematica suggerisce problemi; linguistica decide legittimita; vietato inventare archi",
    }
    (OUT / "LINGUISTIC_DIAGNOSIS_024.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({"conflicts": len(rows), "top_families": by_fam.most_common(5)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
