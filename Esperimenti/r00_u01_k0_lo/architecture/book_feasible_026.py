"""Libro empiricamente fattibile 100/200: CEGIS blocks + MDD + diversita + verify."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from expansion.closed_expand_025 import closed_expand  # noqa: E402
from mcheck.analyze_k03 import editorial_gate  # noqa: E402
from mcheck.cegis_capacity import search_sat_blocks  # noqa: E402
from mcheck.frozen_union_024 import sat_multiset  # noqa: E402
from mcheck.mdd_trace import ClosureMDD  # noqa: E402
from mcheck.prove_scale_025 import build_L  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402

OUT = ROOT / "results"
STUDIO = ROOT / "book_studio"
ARCH = ROOT / "architecture" / "feasible_books_026"


def page_candidates_from_block(block: list[str], L: set[str], gated) -> list[tuple[str, ...]]:
    pages = set()
    # vincoli: ogni pagina e' sottoinsieme del blocco SAT (quindi recuperabile in P3 globale del blocco)
    for r in (2, 3, 4):
        for comb in itertools.combinations(sorted(block), r):
            pages.add(tuple(sorted(comb)))
    # MDD: aggiungi superfici accettanti come "pagine dense" (una chiusura stampata su 1 pagina)
    mdd = ClosureMDD(block, gated, 3, TRUE)
    for seq in mdd.accepting_sequences(800):
        if 3 <= len(seq) <= 4 and set(seq).issubset(block):
            pages.add(tuple(sorted(seq)))
    # filtra: multiset deve essere estendibile a SAT del blocco (sempre vero se subset)
    return sorted(pages)


def verify_book(pages: list[dict], blocks: list[list[str]], L: set[str]) -> dict:
    distinct = len({tuple(p["multiset"]) for p in pages})
    # ogni pagina coperta da almeno un blocco SAT
    uncovered = []
    for p in pages:
        ms = set(p["multiset"])
        if not any(ms.issubset(set(b)) for b in blocks):
            uncovered.append(p["page_id"])
    # dual-check SAT sui blocchi
    block_ok = [sat_multiset(tuple(sorted(b)), L) for b in blocks]
    # campione: ogni blocco ha >=1 chiusura MDD
    gated = editorial_gate(closed_expand, 3)
    mdd_ok = []
    for b in blocks:
        mdd = ClosureMDD(b, gated, 3, TRUE)
        mdd_ok.append(len(mdd.accepting_sequences(50)) > 0)
    return {
        "n_pages": len(pages),
        "distinct_multisets": distinct,
        "diversity_ratio": round(distinct / max(len(pages), 1), 3),
        "uncovered_pages": uncovered[:20],
        "uncovered_n": len(uncovered),
        "blocks_sat_all": all(block_ok),
        "blocks_mdd_all": all(mdd_ok),
        "REPETITION_OF_PRINTED_CONTENT": distinct < len(pages),
        "PAGE_DIVERSITY_PASS": distinct == len(pages) and len(uncovered) == 0,
        "P3_BLOCK_SAT_PASS": all(block_ok),
        "METHODS": ["CEGIS", "NetworkX_clique", "MDD_constraints_first", "SAT_multiset"],
    }


def synthesize(target: int, blocks: list[list[str]], L: set[str]) -> tuple[list[dict], dict]:
    gated = editorial_gate(closed_expand, 3)
    pool: list[tuple[tuple[str, ...], list[str]]] = []
    for b in blocks:
        for ms in page_candidates_from_block(b, L, gated):
            pool.append((ms, b))
    # unicita stretta
    pages = []
    used = set()
    occ = 0
    for ms, b in pool:
        if ms in used:
            continue
        used.add(ms)
        pid = f"p{len(pages)}"
        occs = []
        for form in ms:
            occs.append({"occ_id": f"o{occ}", "form": form, "page_id": pid})
            occ += 1
        pages.append({"page_id": pid, "occurrences": occs, "multiset": list(ms), "block": b})
        if len(pages) >= target:
            break
    ver = verify_book(pages, blocks, L)
    return pages, ver


def write_bundle(book_id: str, title: str, pages: list[dict], blocks: list[list[str]], ver: dict) -> Path:
    bundle = {
        "id": book_id,
        "title": title,
        "profile": "P3_STUDY",
        "tags": ["expand025", "feasible026", "research", "diverse", "not_abcd"],
        "pages": [{"page_id": p["page_id"], "occurrences": p["occurrences"], "multiset": p["multiset"]} for p in pages],
        "n_pages": len(pages),
        "n_occ": sum(len(p["occurrences"]) for p in pages),
        "distinct_page_multisets": ver["distinct_multisets"],
        "blocks_sat": blocks,
        "verification": {
            **ver,
            "linguistic_claim": "MODEL_025_PARTIAL + CEGIS/MDD pipeline",
            "editorial_claim": "NOT_APPROVED",
            "product_target": "100-200 feasibility corridor",
        },
        "engine": {
            "engine_id": "probe025_closed_expand",
            "language_version": "MODEL_025_PARTIAL",
            "lexicon_version": "expansion/lex_expand_025.json",
            "semantic_model": "expansion.closed_expand_025",
            "navigation_profile": "P3_STUDY",
            "closure_policy": "IMP/ADV+NOM+MOD+DUP+TRAIL+CEGIS",
            "min_len": 3,
            "horizon": 6,
            "evidence_reference": "results/BOOK_FEASIBLE_026.json",
        },
        "limits": ["EDITORIAL PENDING", "NON LOCK", "ricerca R00"],
    }
    STUDIO.joinpath("bundles").mkdir(parents=True, exist_ok=True)
    path = STUDIO / "bundles" / f"{book_id}.json"
    path.write_text(json.dumps(bundle, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def main() -> int:
    L, forms = build_L()
    ceg6 = search_sat_blocks(L, forms, target_n=6, max_blocks=24)
    ceg7 = search_sat_blocks(L, forms, target_n=7, max_blocks=16)
    blocks = (ceg7["blocks_sat_L_repaired"] or ceg7["blocks_sat_L"] or []) + (
        ceg6["blocks_sat_L_repaired"] or ceg6["blocks_sat_L"] or []
    )
    ceg = ceg6
    # dedup preferendo blocchi piu grandi
    uniq = []
    seen = set()
    for b in sorted(blocks, key=len, reverse=True):
        k = tuple(sorted(b))
        if k in seen:
            continue
        # evita sottoinsiemi di blocchi gia presi
        if any(set(k).issubset(set(u)) and len(k) < len(u) for u in uniq):
            continue
        seen.add(k)
        uniq.append(list(k))
    blocks = uniq
    if len(blocks) < 2:
        print(json.dumps({"ok": False, "reason": "CEGIS blocks < 2", "cegis": ceg}, indent=2))
        return 1

    ARCH.mkdir(parents=True, exist_ok=True)
    pages100, ver100 = synthesize(100, blocks, L)
    pages200, ver200 = synthesize(200, blocks, L)

    p100 = write_bundle("feasible_026_book100", "Fattibile 026 — 100 pagine (CEGIS+MDD)", pages100, blocks, ver100)
    p200 = None
    if ver200["n_pages"] >= 150:
        p200 = write_bundle(
            "feasible_026_book200",
            f"Fattibile 026 — {ver200['n_pages']} pagine (CEGIS+MDD)",
            pages200,
            blocks,
            ver200,
        )

    # aggiorna catalog
    idx_path = STUDIO / "catalog_index.json"
    if idx_path.exists():
        idx = json.loads(idx_path.read_text(encoding="utf-8"))
        configs = [c for c in (idx.get("configs") or []) if "feasible_026" not in str(c.get("id", ""))]
        for bid, title, pages, ver in (
            ("feasible_026_book100", "Fattibile 026 — 100 pagine", pages100, ver100),
            ("feasible_026_book200", "Fattibile 026 — scala 200", pages200, ver200),
        ):
            if bid.endswith("200") and ver["n_pages"] < 150:
                continue
            configs.append({
                "id": bid,
                "title": title,
                "profile": "P3_STUDY",
                "tags": ["expand025", "feasible026", "research"],
                "bundle": f"bundles/{bid}.json",
                "n_pages": ver["n_pages"],
                "n_occ": sum(len(p["occurrences"]) for p in (pages100 if "100" in bid else pages200)),
            })
        idx["configs"] = configs
        idx_path.write_text(json.dumps(idx, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    report = {
        "ok": ver100["PAGE_DIVERSITY_PASS"] and ver100["P3_BLOCK_SAT_PASS"] and ver100["n_pages"] >= 100,
        "methods_integrated": [
            "EDGE_graph_NetworkX",
            "maximum_clique",
            "exact_SAT_multiset_P3",
            "CEGIS_counterexample_repair",
            "MDD_constraints_first_pure_python",
            "Pareto_hub_selection",
        ],
        "methods_not_installed": ["z3", "ortools", "pycsp3"],
        "methods_note": "equivalenti locali senza nuove dipendenze; SyGuS grammar search = CEGIS su regole/trail",
        "cegis_blocks_n": len(blocks),
        "blocks": blocks,
        "book100": {"path": str(p100), **ver100},
        "book200": {"path": str(p200) if p200 else None, **ver200},
        "baseline_024": {"N5_SAT": 0, "max_clique": 4},
        "now": {"best_block_N": max(len(b) for b in blocks), "clique_meta": ceg["max_clique"]},
        "EDITORIALLY_APPROVED": False,
        "LOCK": False,
        "claim": "creazione libro 100+ pagine empiricamente possibile sotto L_025 + blocchi P3-SAT",
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "BOOK_FEASIBLE_026.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "ok": report["ok"],
        "blocks": len(blocks),
        "p100": ver100["n_pages"],
        "div100": ver100["diversity_ratio"],
        "pass100": ver100["PAGE_DIVERSITY_PASS"],
        "p200": ver200["n_pages"],
        "div200": ver200["diversity_ratio"],
        "methods": report["methods_integrated"],
    }, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
