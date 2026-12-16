"""Famiglie editoriali naturali sul patrimonio 029 (senza filler)."""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from p3c_core_030 import catalog_stats

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "p3c" / "results"
TH = ROOT / "p3c" / "thoughts"


def load_thoughts() -> list[dict]:
    path = TH / "THOUGHTS_EDITORIAL_029.jsonl"
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def load_active_forms() -> list[tuple[str, ...]]:
    rows = []
    for line in (TH / "FORMULATIONS_EDITORIAL_029.jsonl").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        o = json.loads(line)
        fr = tuple(o.get("forms") or [])
        if len(fr) >= 3 and len(set(fr)) == len(fr):
            rows.append(fr)
    return rows


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    thoughts = load_thoughts()
    active = load_active_forms()
    st = catalog_stats(active)
    # famiglie per prefisso di 2 forme
    fam: dict[tuple[str, ...], list[tuple[str, ...]]] = defaultdict(list)
    for s in active:
        fam[s[:2]].append(s)
    branching = []
    for pref, members in fam.items():
        succs = sorted({m[2] for m in members if len(m) > 2})
        if len(succs) >= 2:
            branching.append({
                "prefix": list(pref),
                "successors": succs,
                "members_n": len(members),
                "advantage": {
                    "singleton_broken": len(succs) > 1,
                    "new_starts_possible": [w for w in succs if w in set(st["starts"])],
                },
            })
    # singleton analysis: quali possono diventare multifunzione come inizi?
    starts = set(st["starts"])
    sing = st["S_singletons"]
    opportunities = []
    for w in sing[:80]:
        opportunities.append({
            "form": w,
            "is_start": w in starts,
            "needed_as_start_to_help_all_start": w not in starts,
            "editorial_note": (
                "serve una formulazione naturale che INIZIA con questa forma "
                "oppure una prosecuzione alternativa allo stesso prefisso"
                if w not in starts else "gia inizio valido"
            ),
        })
    # proposte di famiglie illustrative (non filler): basate su pensieri esistenti
    proposed = [
        {
            "family": "silenzio_custodisce",
            "base": "Il silenzio custodisce ricordi/segreti/domande",
            "existing": [t["text"] for t in thoughts if "silenzio custodisce" in t["text"].casefold()],
            "gap": "custodisce non e' inizio: aggiungere chiusure che iniziano da custodisce e' innaturale; meglio nuove prosecuzioni o accettare window",
        },
        {
            "family": "posso_cambiare",
            "base": "Posso cambiare direzione/ritmo",
            "existing": [t["text"] for t in thoughts if t["text"].lower().startswith("posso cambiare")],
            "gap": "estendere con continuazioni naturali senza slogan",
        },
    ]
    report = {
        "thoughts_preserved_n": len(thoughts),
        "active_formulations_n": len(active),
        "branching_families_n": len(branching),
        "branching_sample": sorted(branching, key=lambda x: -len(x["successors"]))[:20],
        "singleton_opportunities_sample": opportunities[:30],
        "S_n": st["S_n"],
        "starts_n": st["starts_n"],
        "proposed_family_studies": proposed,
        "no_filler": True,
        "no_arbitrary_synonyms": True,
        "EDITORIALLY_APPROVED": False,
        "NOTE": "Non eliminare tutti i singleton per forza; misurare vantaggio reale.",
    }
    (OUT / "FAMILIES_EDITORIAL_030.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    # CSV famiglie
    lines = ["prefix,successors_n,successors,members_n"]
    for b in branching:
        lines.append(
            f"\"{' '.join(b['prefix'])}\",{len(b['successors'])},\"{'|'.join(b['successors'])}\",{b['members_n']}"
        )
    (TH / "FAMILIES_BRANCHING_030.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({
        "thoughts": len(thoughts),
        "active": len(active),
        "branching": len(branching),
        "S": st["S_n"],
        "starts": st["starts_n"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
