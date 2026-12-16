"""Laboratorio sintesi/verifica globale libro (Prompt 027)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mcheck.book_global_m4 import inventory_from_bundle, load_bundle, metrics, verify_book  # noqa: E402
from mcheck.cegis_inventory_027 import cegis_loop, verify_inventory  # noqa: E402
from mcheck.analyze_k03 import editorial_gate  # noqa: E402
from expansion.closed_expand_025 import closed_expand  # noqa: E402
from mcheck.frozen_union_024 import sat_multiset  # noqa: E402
from mcheck.prove_scale_025 import build_L  # noqa: E402

OUT = ROOT / "results"
BUNDLES = ROOT / "book_studio" / "bundles"


def fixture_positive_blocks(L: set[str]) -> list[dict]:
    blocks = [
        ["ascolta", "ancora", "dentro", "forse", "piano", "sempre"],
        ["ascolta", "ancora", "dentro", "forse", "lento", "oggi", "sempre"],
    ]
    rows = []
    for b in blocks:
        ok = sat_multiset(tuple(sorted(b)), L)
        rows.append({"block": b, "BLOCK_M4": ok, "label": "BLOCK_M4"})
    return rows


def synthesize_small_certified(gated) -> dict:
    """Sintesi piccola verificata (non scala prodotto): N<=7 sotto teorema."""
    report = cegis_loop(
        alphabet=[
            "ascolta", "ancora", "dentro", "forse", "piano", "sempre", "ora", "qui",
        ],
        target_n=5,
        max_rounds=12,
        H=7,
    )
    return report


def dossier(distance: dict) -> dict:
    return {
        "target": "100-200 pagine tascabili dense miste P3",
        "demonstrated_global_M4": distance.get("max_certified_N"),
        "block_sat_max_N": distance.get("block_sat_max_N"),
        "books_026_global": "FALSE",
        "obstacles": [
            "count_IMP>1 nei bundle 026",
            "count_ADV>>6 nei bundle 026",
            "L compilato incompleto (sound subset)",
            "probe linguistico != G0-G3",
            "composizione blocchi SAT non preserva M4",
        ],
        "authorial_decisions_open": [
            "Accettare profilo navigazione non-P3 globale (P1/P2/blocchi con barriere)?",
            "Allentare densita / ripetizioni editoriali?",
            "Espandere famiglie lessicali oltre IMP/ADV con proprieta LexDB reali?",
            "Accettare H e min_len diversi?",
            "Promuovere solo nuclei certificati finche M4 globale manca?",
        ],
    }


def main() -> int:
    L, forms = build_L()
    gated = editorial_gate(closed_expand, 3)
    books = {}
    for name in ("feasible_026_book100.json", "feasible_026_book200.json"):
        p = BUNDLES / name
        if p.exists():
            books[name] = verify_book(load_bundle(p))
    # nucleo storico se presente
    hist = {}
    for name in ("k0_s08.json",):
        p = BUNDLES / name
        if p.exists():
            b = load_bundle(p)
            inv = inventory_from_bundle(b)
            hist[name] = {"metrics": metrics(inv), "n_pages": len(b.get("pages") or [])}

    synth = synthesize_small_certified(gated)
    blocks = fixture_positive_blocks(L)
    max_cert = None
    if synth.get("result") == "SAT" and synth.get("m"):
        max_cert = sum(synth["m"].values())
    distance = {
        "max_certified_N": max_cert,
        "block_sat_max_N": max((len(x["block"]) for x in blocks if x["BLOCK_M4"]), default=0),
        "product_gap_pages": "100-200 non raggiunti sotto BOOK_M4_GLOBAL",
    }
    report = {
        "lab": "book_global_lab_027",
        "inputs": {
            "lexicon": "expansion/lex_expand_025.json",
            "rules": "closed_expand_025",
            "profile": "P3_STUDY",
            "min_len": 3,
            "H": 7,
        },
        "labels": [
            "BLOCK_M4",
            "PAGE_LOCAL_PROPERTY",
            "BOOK_M4_WITHIN_H",
            "BOOK_M4_GLOBAL",
            "COVERAGE",
            "EDITORIAL_STATUS",
        ],
        "positive_blocks": blocks,
        "negative_books_026": {
            k: {
                "BOOK_M4_GLOBAL": v["BOOK_M4_GLOBAL"],
                "P3_BOOK_M4_TRUE": v["P3_BOOK_M4_TRUE"],
                "gpt_cex": [c["id"] for c in v["gpt_counterexamples"] if c["fails_recovery"]],
            }
            for k, v in books.items()
        },
        "historical": hist,
        "synthesis_small": synth,
        "distance": distance,
        "dossier": dossier(distance),
        "L_status": "L_SOUND_SUBSET",
        "EDITORIALLY_APPROVED": False,
        "LOCK": False,
        "K0": "CERTIFICATE_PROPOSED",
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "BOOK_GLOBAL_LAB_027.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "books": report["negative_books_026"],
        "synth": synth.get("result"),
        "max_certified_N": max_cert,
        "block_max": distance["block_sat_max_N"],
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
