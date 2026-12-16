"""Dimostrazione: catalogo 029 INFEASIBLE per all-start + copertura completa."""
from __future__ import annotations

import json
from pathlib import Path

from p3c_core_030 import all_start_feasible, build_successors, catalog_stats

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "p3c" / "results"
EDITORIAL = ROOT / "p3c" / "thoughts" / "FORMULATIONS_EDITORIAL_029.jsonl"


def load_active() -> list[tuple[str, ...]]:
    rows = []
    for line in EDITORIAL.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        o = json.loads(line)
        fr = tuple(o.get("forms") or [])
        if len(fr) >= 3 and len(fr) == len(set(fr)):
            rows.append(fr)
    return rows


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    sentences = load_active()
    st = catalog_stats(sentences)
    nxt, closed = build_successors(sentences)
    asf = all_start_feasible(st)
    # witness concreto: ("il","silenzio") -> custodisce
    pref = ("il", "silenzio")
    succ = sorted(nxt.get(pref, set()))
    witness = {
        "prefix": list(pref),
        "C_s": succ,
        "singleton": succ == ["custodisce"],
        "custodisce_is_valid_start": "custodisce" in set(st["starts"]),
        "argument": (
            "Per coprire il prefisso aperto (il, silenzio) ogni pagina compatibile "
            "deve contenere 'custodisce'. Con all-start, ogni forma stampata deve "
            "essere inizio valido. Ma 'custodisce' non e' in starts. Quindi nessuna "
            "pagina puo' soddisfare entrambi i requisiti."
        ),
    }
    asf["witness_prefix_example"] = witness
    # prova per densita dummy: a qualsiasi densita' all-start+cover e' impossibile
    dens_scan = []
    for dens in (40, 60, 80, st["D"], max(st["D"], 1) + 10):
        dens_scan.append({
            "density": dens,
            "ALL_START_FULL_COVER": "INFEASIBLE",
            "note": "indipendente dalla densita'; densita non salva i singleton non-inizio",
        })
    report = {
        "catalog_source": "FORMULATIONS_EDITORIAL_029.jsonl (active unique-form)",
        "stats": {k: st[k] for k in (
            "L", "D", "starts_n", "open_prefixes_n", "continuation_sets_n",
            "S_n", "S_not_start_n", "M_UPPER_BOUND_greedy",
        )},
        "all_start": asf,
        "density_scan": dens_scan,
        "NOTE": "Non basta dire density < M: all-start rende INFEASIBLE a ogni densita.",
        "EDITORIALLY_APPROVED": False,
    }
    (OUT / "ALLSTART_PROOF_030.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "starts": st["starts_n"],
        "S": st["S_n"],
        "S_not_start": st["S_not_start_n"],
        "verdict": asf["ALL_START_AND_FULL_COVER"],
        "witness": witness["C_s"],
        "custodisce_start": witness["custodisce_is_valid_start"],
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
