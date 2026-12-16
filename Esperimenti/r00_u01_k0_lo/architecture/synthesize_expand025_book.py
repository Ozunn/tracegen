"""Sintesi libro ricerca 025: 100+ pagine con multiseti distinti da blocchi SAT N=6."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mcheck.frozen_union_024 import sat_multiset  # noqa: E402
from mcheck.prove_scale_025 import build_L  # noqa: E402

OUT = ROOT / "architecture" / "expand_books_025"
STUDIO = ROOT / "book_studio"

BLOCKS = [
    ["ascolta", "ancora", "dentro", "forse", "piano", "sempre"],
    ["osserva", "ancora", "qui", "forse", "piano", "sempre"],
    ["respira", "qui", "ora", "piano", "forse", "sempre"],
    ["cambia", "ancora", "dentro", "forse", "piano", "oggi"],
    ["ascolta", "quiete", "dentro", "forse", "piano", "ancora"],
    ["osserva", "silenzio", "dentro", "forse", "lento", "sempre"],
]


def all_page_multisets(words: list[str]) -> list[tuple[str, ...]]:
    out = []
    for r in (2, 3):
        for comb in itertools.combinations(words, r):
            out.append(tuple(sorted(comb)))
            if r == 2:
                continue
            # una permutazione di ordine tipografico diversa conta come stesso multiset
    return sorted(set(out))


def main() -> int:
    L, _ = build_L()
    ok_blocks = [b for b in BLOCKS if sat_multiset(tuple(sorted(b)), L)]
    if len(ok_blocks) < 2:
        print(json.dumps({"ok": False, "reason": "blocchi SAT insufficienti", "n": len(ok_blocks)}))
        return 1

    candidates: list[tuple[tuple[str, ...], list[str]]] = []
    for b in ok_blocks:
        for ms in all_page_multisets(b):
            candidates.append((ms, b))

    # privilegia unicita assoluta del multiset
    pages = []
    used = set()
    occ_id = 0
    for ms, block in candidates:
        if ms in used:
            continue
        used.add(ms)
        pid = f"p{len(pages)}"
        occs = []
        for form in ms:
            occs.append({"occ_id": f"o{occ_id}", "form": form, "page_id": pid})
            occ_id += 1
        pages.append({"page_id": pid, "occurrences": occs, "multiset": list(ms), "block": block})
        if len(pages) >= 200:
            break

    # se <100, aggiungi pagine a 1 forma? no — min densita: raddoppia con ordine diverso non cambia multiset
    # meglio blocchi misti cross-SAT: unione di 2 forme da blocchi diversi se EDGE lo consente e' rischioso
    # invece: pagine 4-forme sottoinsieme del blocco
    if len(pages) < 100:
        for b in ok_blocks:
            for comb in itertools.combinations(b, 4):
                ms = tuple(sorted(comb))
                if ms in used:
                    continue
                used.add(ms)
                pid = f"p{len(pages)}"
                occs = []
                for form in ms:
                    occs.append({"occ_id": f"o{occ_id}", "form": form, "page_id": pid})
                    occ_id += 1
                pages.append({"page_id": pid, "occurrences": occs, "multiset": list(ms), "block": b})
                if len(pages) >= 100:
                    break
            if len(pages) >= 100:
                break

    n100 = pages[:100]
    n200 = pages[:200] if len(pages) >= 200 else pages
    distinct100 = len({tuple(p["multiset"]) for p in n100})
    distinct_all = len({tuple(p["multiset"]) for p in pages})

    book100 = {
        "id": "expand_025_book100",
        "title": "Studio 025 — 100 pagine distinte (blocchi SAT N=6)",
        "profile": "P3_STUDY",
        "tags": ["expand025", "research", "diverse", "not_abcd"],
        "pages": [{"page_id": p["page_id"], "occurrences": p["occurrences"], "multiset": p["multiset"]} for p in n100],
        "n_pages": len(n100),
        "n_occ": sum(len(p["occurrences"]) for p in n100),
        "distinct_page_multisets": distinct100,
        "blocks_sat": ok_blocks,
        "verification": {
            "blocks_M4_SAT": True,
            "B_block": 6,
            "REPETITION_OF_PRINTED_CONTENT": False,
            "linguistic_claim": "MODEL_025_CANDIDATE",
            "editorial_claim": "NOT_APPROVED",
            "PAGE_DIVERSITY_RATIO": round(distinct100 / max(len(n100), 1), 3),
        },
        "engine": {
            "engine_id": "probe025_closed_expand",
            "language_version": "MODEL_025_PARTIAL",
            "navigation_profile": "P3_STUDY",
            "closure_policy": "expansion.closed_expand_025",
            "min_len": 3,
            "horizon": 6,
            "evidence_reference": "results/PROVE_SCALE_025.json",
            "lexicon_version": "expansion/lex_expand_025.json",
            "semantic_model": "expansion.closed_expand_025",
        },
        "limits": ["EDITORIAL PENDING", "ricerca R00", "non LOCK"],
    }

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "book100").mkdir(exist_ok=True)
    (OUT / "book100" / "BOOK_MANIFEST.json").write_text(json.dumps({
        "kind": "EXPAND_025_RESEARCH_100",
        "n_pages": book100["n_pages"],
        "n_occurrences": book100["n_occ"],
        "distinct_multisets": distinct100,
        "REPETITION_OF_PRINTED_CONTENT": False,
        "diversity_ratio": book100["verification"]["PAGE_DIVERSITY_RATIO"],
    }, indent=2) + "\n", encoding="utf-8")
    (STUDIO / "bundles").mkdir(parents=True, exist_ok=True)
    (STUDIO / "bundles" / "expand_025_book100.json").write_text(
        json.dumps(book100, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    if len(pages) >= 120:
        book200 = dict(book100)
        book200["id"] = "expand_025_book_scale"
        book200["title"] = f"Studio 025 — {len(n200)} pagine distinte"
        book200["pages"] = [{"page_id": p["page_id"], "occurrences": p["occurrences"], "multiset": p["multiset"]} for p in n200]
        book200["n_pages"] = len(n200)
        book200["n_occ"] = sum(len(p["occurrences"]) for p in n200)
        book200["distinct_page_multisets"] = len({tuple(p["multiset"]) for p in n200})
        (STUDIO / "bundles" / "expand_025_book_scale.json").write_text(
            json.dumps(book200, ensure_ascii=False) + "\n", encoding="utf-8"
        )

    idx_path = STUDIO / "catalog_index.json"
    if idx_path.exists():
        idx = json.loads(idx_path.read_text(encoding="utf-8"))
        configs = [c for c in (idx.get("configs") or []) if not str(c.get("id", "")).startswith("expand_025")]
        configs.append({
            "id": "expand_025_book100",
            "title": book100["title"],
            "profile": "P3_STUDY",
            "tags": book100["tags"],
            "bundle": "bundles/expand_025_book100.json",
            "n_pages": book100["n_pages"],
            "n_occ": book100["n_occ"],
        })
        idx["configs"] = configs
        idx_path.write_text(json.dumps(idx, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    report = {
        "ok": True,
        "n_pages_available": len(pages),
        "n_pages_100": len(n100),
        "distinct_100": distinct100,
        "diversity_ratio_100": round(distinct100 / max(len(n100), 1), 3),
        "blocks_sat_n": len(ok_blocks),
        "blocks": ok_blocks,
        "distinct_all": distinct_all,
        "EDITORIALLY_APPROVED": False,
    }
    (ROOT / "results" / "BOOK100_025.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if distinct100 >= 85 else 1


if __name__ == "__main__":
    raise SystemExit(main())
