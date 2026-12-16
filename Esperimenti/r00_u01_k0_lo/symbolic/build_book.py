"""Costruisce libro S00 + bundle Book Studio da famiglia fattorizzabile."""
from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any

from symbolic import family_spec as FS
from symbolic.combinatorics import cartesian, subsets
from symbolic.preflight import preflight_book, preflight_symbol
from symbolic.verify_trace import verify_trace

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "symbolic" / "out"
STUDIO = ROOT / "book_studio"


def build_pages(seed: int = FS.SEED) -> dict[str, Any]:
    rng = random.Random(seed)
    pages: list[dict] = []
    symbol_forms: dict[str, list[list[str]]] = {}
    for sym in FS.SYMBOLS:
        vocab = list(FS.LEXICA[sym])
        subs = subsets(vocab, FS.D)
        assert len(subs) == FS.P_SYMBOL
        symbol_forms[sym] = [list(s) for s in subs]
        for si, forms in enumerate(subs):
            pid = f"p_{sym}_{''.join(forms)}"
            # ordine grafico mescolato; unicita' = insieme
            graphic = list(forms)
            rng.shuffle(graphic)
            occs = []
            for i, form in enumerate(graphic):
                occs.append(
                    {
                        "occ_id": f"{pid}_o{i}",
                        "form": form,
                        "page_id": pid,
                        "symbol": sym,
                        "family_id": FS.FAMILY_ID,
                    }
                )
            pages.append(
                {
                    "page_id": pid,
                    "symbol": sym,
                    "symbol_label": FS.SYMBOL_LABELS[sym],
                    "sequence_miniature": list(FS.SYMBOLS),
                    "occurrences": occs,
                    "multiset": graphic,
                    "form_set": list(forms),
                }
            )
    order = list(range(len(pages)))
    rng.shuffle(order)
    pages = [pages[i] for i in order]
    # rinumerazione display stabile post-shuffle
    for i, p in enumerate(pages):
        p["page_index"] = i
        p["page_number"] = i + 1
    return {"pages": pages, "symbol_forms": symbol_forms, "seed": seed}


def build_bundle(built: dict[str, Any]) -> dict[str, Any]:
    lex_lists = [FS.LEXICA[s] for s in FS.SYMBOLS]
    product = cartesian(lex_lists)
    closed = [" ".join(t) for t in product]
    sym_reports = {}
    for sym in FS.SYMBOLS:
        pforms = [p["form_set"] for p in built["pages"] if p["symbol"] == sym]
        sym_reports[sym] = preflight_symbol(
            FS.LEXICA[sym], pforms, d=FS.D, r_max=FS.R_MAX
        )
    pre = preflight_book(sym_reports, len(product))
    machine = []
    fam_syms = list(FS.SYMBOLS)
    for t in product:
        # percorso famiglia dichiarato esplicito (non None → non UNKNOWN path)
        machine.append(verify_trace(list(t), fam_syms))
    n_pass = sum(1 for r in machine if r["overall_machine"] == "PASS_MACHINE")
    bundle = {
        "id": "CURRENT",
        "title": "Micro-oracolo simbolico S00 (CANDIDATE)",
        "profile": "SYMBOLIC_PATH",
        "family_id": FS.FAMILY_ID,
        "family_status": FS.STATUS,
        "schema": FS.SCHEMA_NAME,
        "tags": ["symbolic", "s00", "candidate"],
        "engine": {
            "engine_id": "symbolic_path",
            "builder": "symbolic/build_book.py",
            "language_version": "S00_V2S_ADJFP",
        },
        "seed": built["seed"],
        "pages": built["pages"],
        "closed_surfaces": closed,
        "closed_surfaces_n": len(closed),
        "thoughts": [{"surface": s, "status": "GENERATED_PRODUCT"} for s in closed],
        "manifest": {
            "metrics": {
                "n_pages": len(built["pages"]),
                "n_forms": sum(len(v) for v in FS.LEXICA.values()),
                "n_occ": sum(len(p["occurrences"]) for p in built["pages"]),
                "product_n": len(product),
                "symbols": list(FS.SYMBOLS),
            },
            "lexica": FS.LEXICA,
            "lock": FS.LOCK,
        },
        "verification": {
            "preflight": pre,
            "machine_pass_n": n_pass,
            "machine_total": len(machine),
            "CERTIFIED": False,
            "EDITORIAL_APPROVED": False,
            "SCALE_100x60_DEMONSTRATED": False,
        },
        "limits": {
            "note": "micro-gate S00; non scala commerciale",
            "no_digital_filter_for_reader": True,
        },
    }
    return bundle, machine, pre


def _load_editorial_annotations() -> dict[str, dict]:
    ep = OUT / "TRACES_81_EDITORIAL.jsonl"
    by_surface: dict[str, dict] = {}
    if not ep.exists():
        return by_surface
    for line in ep.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        surf = row.get("surface") or ""
        if surf:
            by_surface[surf] = row
    return by_surface


def write_outputs(bundle: dict, machine: list, pre: dict) -> dict[str, str]:
    OUT.mkdir(parents=True, exist_ok=True)
    paths = {}
    bp = STUDIO / "bundles" / "CURRENT_BOOK.json"
    bp.write_text(json.dumps(bundle, ensure_ascii=False, indent=2), encoding="utf-8")
    paths["bundle"] = str(bp)
    (OUT / "PREFLIGHT_S00.json").write_text(json.dumps(pre, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "VERIFY_81_MACHINE.json").write_text(
        json.dumps({"rows": machine, "n": len(machine)}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    prev = _load_editorial_annotations()
    lines = []
    for i, row in enumerate(machine, 1):
        old = prev.get(row["surface"]) or {}
        lines.append(
            json.dumps(
                {
                    "trace_id": old.get("trace_id") or f"t{i:03d}",
                    "surface": row["surface"],
                    "words": row["words"],
                    "overall_machine": row["overall_machine"],
                    "S_human": old.get("S_human") or "UNKNOWN",
                    "S_ai_assisted": old.get("S_ai_assisted"),
                    "notes": old.get("notes") or "",
                },
                ensure_ascii=False,
            )
        )
    ep = OUT / "TRACES_81_EDITORIAL.jsonl"
    ep.write_text("\n".join(lines) + "\n", encoding="utf-8")
    paths["editorial"] = str(ep)
    return paths
