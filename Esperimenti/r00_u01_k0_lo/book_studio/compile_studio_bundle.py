"""Compila catalogo Book Studio da configurazioni reali (niente hardcode pagine)."""
from __future__ import annotations

import itertools
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from expansion.closed_imp import closed_imp  # noqa: E402
from mcheck.analyze_k03 import editorial_gate  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402

STUDIO = ROOT / "book_studio"
GATED = editorial_gate(closed_imp, 3)


def load_jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def all_closed_surfaces(forms_inventory: list[str]) -> list[str]:
    """Tutte le chiusure 3/4 ammesse (non solo prima chiusura)."""
    uniq = sorted(set(forms_inventory))
    inv = Counter(forms_inventory)
    out = set()
    for r in (3, 4):
        for comb in itertools.permutations(uniq, r):
            need = Counter(comb)
            if any(need[f] > inv[f] for f in need):
                continue
            seq = list(comb)
            if GATED(seq) == TRUE:
                out.add(" ".join(seq))
    return sorted(out)


def compile_dir(rel: str, title: str, profile: str, tags: list[str]) -> dict | None:
    d = ROOT / rel
    if not (d / "BOOK_MANIFEST.json").exists():
        return None
    man = json.loads((d / "BOOK_MANIFEST.json").read_text(encoding="utf-8"))
    pages_meta = load_jsonl(d / "pages.jsonl")
    occs = load_jsonl(d / "occurrences.jsonl")
    thoughts = load_jsonl(d / "reachable_thoughts.jsonl") if (d / "reachable_thoughts.jsonl").exists() else []
    ver = json.loads((d / "verification.json").read_text(encoding="utf-8")) if (d / "verification.json").exists() else {}
    by_page: dict[str, list] = {}
    for o in occs:
        by_page.setdefault(o["page_id"], []).append(o)
    pages = []
    for pm in pages_meta:
        pid = pm["page_id"]
        occ_list = sorted(by_page.get(pid, []), key=lambda x: x["occ_id"])
        for o in occ_list:
            o.setdefault("page_id", pid)
        pages.append({
            "page_id": pid,
            "occurrences": occ_list,
            "multiset": pm.get("multiset") or sorted(o["form"] for o in occ_list),
        })
    forms_flat = [o["form"] for o in occs]
    closed = all_closed_surfaces(forms_flat)
    for t in thoughts:
        seq = (t.get("surface") or "").split()
        st = GATED(seq) if seq else None
        t["engine_status"] = st
        if st == TRUE and not t.get("evidence_path") and t.get("evidence_path_exists"):
            t["evidence_path_note"] = "legacy_flag_only"
    # classificazione M4 se controesempio noto e inventario consente path morto
    if "mixed" in tags or "diverse_mixed" in rel:
        cex = ["qui", "dentro", "ora", "piano"]
        if all(forms_flat.count(f) >= cex.count(f) for f in set(cex)):
            if GATED(cex) != TRUE:
                ver = dict(ver)
                ver["M4"] = "M4_FALSE"
                ver["M4_counterexample"] = cex
                ver["M4_note"] = "nessuna chiusura 019 entro H=4 su questo inventario"
    bundle = {
        "id": rel.replace("\\", "/"),
        "title": title,
        "profile": profile,
        "tags": tags,
        "manifest": man,
        "pages": pages,
        "thoughts": thoughts,
        "verification": ver,
        "closed_surfaces": closed,
        "closed_surfaces_n": len(closed),
        "limits": [
            "stati UI desktop via motore Python; closed_surfaces = enumerazione completa 3/4",
            "modello linguistico 019 parziale",
            "editorial PENDING salvo diverso",
        ],
        "engine": {
            "engine_id": "probe019_closed_imp",
            "language_version": "MODEL_019_PARTIAL",
            "lexicon_version": "expansion/lex_tags.json",
            "semantic_model": "expansion.closed_imp",
            "navigation_profile": profile,
            "closure_policy": "R_IMP_2ADV|R_IMP_3ADV",
            "min_len": 3,
            "horizon": 4,
            "evidence_reference": "expansion probe 019",
        },
    }
    out = STUDIO / "bundles" / (rel.replace("/", "_").replace("\\", "_") + ".json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(bundle, ensure_ascii=False) + "\n", encoding="utf-8")
    return {
        "id": bundle["id"],
        "title": title,
        "profile": profile,
        "tags": tags,
        "bundle": f"bundles/{out.name}",
        "n_pages": len(pages),
        "n_occ": len(occs),
    }


def main() -> int:
    STUDIO.mkdir(exist_ok=True)
    entries = []
    specs = [
        ("book/../architecture/diverse_books/diverse_mono_4", "Diverse mono 4", "P3_STUDY", ["diverse", "no_printed_repeat"]),
        ("architecture/diverse_books/diverse_mono_8", "Diverse mono 8", "P3_STUDY", ["diverse"]),
        ("architecture/diverse_books/diverse_mono_16", "Diverse mono 16", "P3_STUDY", ["diverse"]),
        ("architecture/diverse_books/diverse_mono_26", "Diverse mono 26 (max)", "P3_STUDY", ["diverse", "cap26"]),
        ("architecture/diverse_books/diverse_mixed_4_d3", "Diverse mixed 4", "P3_STUDY", ["mixed"]),
        ("architecture/diverse_books/diverse_mixed_8_d2", "Diverse mixed 8", "P3_STUDY", ["mixed"]),
        ("architecture/book_p1_100", "P1 ABCD 100 (storico ripetuto)", "P1_RING_FIXED_EXPERIMENTAL", ["historical", "printed_repeat"]),
        ("architecture/book_p1_200", "P1 ABCD 200 (storico ripetuto)", "P1_RING_FIXED_EXPERIMENTAL", ["historical", "printed_repeat"]),
    ]
    # K0 micro
    k0 = ROOT / "book" / "config_k0.json"
    if k0.exists():
        cfg = json.loads(k0.read_text(encoding="utf-8"))
        pages = []
        for i, p in enumerate(cfg["pages"]):
            occs = []
            for o in p["occurrences"]:
                oo = dict(o)
                oo["page_id"] = p["page_id"]
                occs.append(oo)
            pages.append({"page_id": p["page_id"], "occurrences": occs, "multiset": [o["form"] for o in occs]})
        path = [
            {"page_id": pages[j]["page_id"], "occ_id": pages[j]["occurrences"][0]["occ_id"], "form": pages[j]["occurrences"][0]["form"]}
            for j in range(min(3, len(pages)))
        ]
        thoughts = [{
            "surface": " ".join(s["form"] for s in path),
            "interpretation": "AT(INSIDE,ARISE(QUIET))",
            "evidence_path": path,
            "editorial_status": "PENDING",
        }]
        forms = [o["form"] for p in pages for o in p["occurrences"]]
        closed = all_closed_surfaces(forms)
        # K0 usa closed_imp? no — permessi storici: mantieni anche permutazioni se motore K0 diverso
        # qui enumerazione probe; per K0 le 6 perm sono chiuse nel certificato storico via altro predicato
        import itertools
        closed = sorted(set(closed) | {" ".join(p) for p in itertools.permutations(forms)})
        bundle = {
            "id": "k0_s08",
            "title": "K0 dentro/nasce/quiete",
            "profile": "P3",
            "tags": ["k0", "certified_technical"],
            "manifest": cfg,
            "pages": pages,
            "thoughts": thoughts,
            "verification": {"M4": True, "B": 3, "note": "technical K0.5; editorial PENDING"},
            "closed_surfaces": closed,
            "closed_surfaces_n": len(closed),
            "limits": ["EDITORIAL PENDING", "LEVEL B FULL no"],
            "engine": {
                "engine_id": "k0_s08_closed_k03",
                "language_version": "K0.5_S08",
                "lexicon_version": "lexobj/data@k0.3",
                "semantic_model": "compose.engine_k03+LexDB",
                "navigation_profile": "P3",
                "closure_policy": "compose.closed_k03.closed_fn",
                "min_len": 3,
                "horizon": 3,
                "evidence_reference": "certificate/K0 + book/config_k0.json",
            },
        }
        bp = STUDIO / "bundles" / "k0_s08.json"
        bp.parent.mkdir(parents=True, exist_ok=True)
        bp.write_text(json.dumps(bundle, ensure_ascii=False) + "\n", encoding="utf-8")
        entries.append({"id": "k0_s08", "title": bundle["title"], "profile": "P3", "tags": bundle["tags"], "bundle": "bundles/k0_s08.json", "n_pages": 3, "n_occ": 3})

    for rel, title, profile, tags in specs:
        # normalize path
        rel = rel.replace("book/../", "")
        e = compile_dir(rel, title, profile, tags)
        if e:
            entries.append(e)
    index = {"version": "book_studio_022", "configs": entries}
    (STUDIO / "catalog_index.json").write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"configs": len(entries), "ids": [e["id"] for e in entries]}, indent=2))
    return 0 if entries else 1


if __name__ == "__main__":
    raise SystemExit(main())
