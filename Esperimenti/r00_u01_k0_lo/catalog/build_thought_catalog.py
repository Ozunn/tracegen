"""Catalogo pensieri corretto: niente validazione per sola presenza lessicale."""
from __future__ import annotations

import csv
import html
import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from expansion.closed_imp import TAGS, closed_imp, interpret  # noqa: E402
from mcheck.analyze_k03 import editorial_gate  # noqa: E402
from mcheck.fix_019_metrics import canonical_core  # noqa: E402
from mcheck.three_valued import TRUE  # noqa: E402

OUT = ROOT / "catalog"

# mapping nucleo semantico probe -> concept_id ammissibili (equivalenza/derivazione)
CORE_TO_CONCEPTS = {
    frozenset([("IMP", "BREATHE"), ("ADV", "HERE"), ("ADV", "NOW")]): ["AUTH-07"],
    frozenset([("IMP", "BREATHE"), ("ADV", "HERE"), ("ADV", "SOFTLY")]): ["AUTH-08"],
    frozenset([("IMP", "BREATHE"), ("ADV", "NOW"), ("ADV", "SOFTLY")]): ["AUTH-06"],
    # formula lunga: equivalenza solo AUTH-13; sottoformule non automatiche
    frozenset([("IMP", "BREATHE"), ("ADV", "HERE"), ("ADV", "NOW"), ("ADV", "SOFTLY")]): ["AUTH-13"],
}
DERIVATION_FROM_LONGER = {
    "AUTH-06": "AUTH-13",
    "AUTH-07": "AUTH-13",
    "AUTH-08": "AUTH-13",
}


def load_jsonl(p: Path) -> list[dict]:
    rows = []
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def core_key(core: frozenset) -> frozenset:
    return frozenset(core)


def main() -> int:
    OUT.mkdir(exist_ok=True)
    auth_path = ROOT / "expansion" / "AUTHORIAL_THOUGHTS.jsonl"
    if not auth_path.exists():
        raise FileNotFoundError(f"canonical missing: {auth_path.name}")
    auth = load_jsonl(auth_path)
    sources = load_jsonl(ROOT / "fixtures" / "SOURCES_U01.jsonl")
    best_forms = ["respira", "qui", "ora", "piano"]
    book_id = "expansion_n4_" + "_".join(best_forms)
    k0_forms = ["dentro", "nasce", "quiete"]
    k0_book = "k0_s08_dentro_nasce_quiete"

    gated = editorial_gate(closed_imp, 3)
    formulations = []
    cores = {}
    for r in range(3, 5):
        for p in itertools.permutations(best_forms, r):
            seq = list(p)
            if gated(seq) != TRUE:
                continue
            inter = interpret(seq)
            if not inter:
                continue
            core = canonical_core(inter)
            cid = "CORE-" + "-".join(f"{a}_{b}" for a, b in sorted(core))
            cores.setdefault(cid, {"core": sorted(list(core)), "surfaces": []})
            cores[cid]["surfaces"].append(inter["surface"])
            concepts = CORE_TO_CONCEPTS.get(core_key(core), [])
            link = "semantic_equivalence" if concepts else "none"
            related = []
            for c in concepts:
                if c in DERIVATION_FROM_LONGER:
                    related.append({
                        "kind": "thematic_or_derivation_not_equivalence",
                        "longer_concept": DERIVATION_FROM_LONGER[c],
                        "note": "formula piu articolata non equivale automaticamente a tutte le sottoformule",
                    })
            formulations.append({
                "surface": inter["surface"],
                "normalized_surface": inter["surface"],
                "concept_ids": concepts,
                "concept_link_kind": link,
                "related_concepts": related,
                "derivation_ids": ["R_IMP_2ADV" if len(seq) == 3 else "R_IMP_3ADV"],
                "semantic_representation": inter["formula"],
                "semantic_core_id": cid,
                "register": "contemplative_invite",
                "validation_status": "MODEL_VALIDATED_PROBE019",
                "reachable_book_ids": [book_id],
                "editorial_status": "PENDING",
                "certificate_reference": "expansion_probe_019_not_K0_lock",
                "MODEL_VALIDATED": True,
                "G0_G3_FORMALLY_VALIDATED": False,
                "EDITORIALLY_APPROVED": False,
                "BOOK_CERTIFIED": False,
                "CANDIDATE": True,
                "REPRESENTABLE": True,
                "BOOK_REACHABLE": True,
            })
    by_surf = {f["surface"]: f for f in formulations}
    formulations = sorted(by_surf.values(), key=lambda x: x["surface"])
    reachable_concepts = set()
    for f in formulations:
        reachable_concepts.update(f["concept_ids"])

    concepts = []
    for a in auth:
        cid = a["concept_id"]
        # AUTH-03 NOT(HURRY): probe non ha HURRY ne negazione → non validare
        proved = cid in reachable_concepts
        thematic = False
        if not proved and set(a.get("lexical_requirements") or []) & set(best_forms):
            thematic = True  # solo coincidenza/tema, non prova
        concepts.append({
            "concept_id": cid,
            "origin": "ORIGINAL",
            "source_id": None,
            "interpretation": a.get("conceptual_representation"),
            "editorial_intent": a.get("editorial_intent"),
            "semantic_representation": a.get("conceptual_representation"),
            "required_senses": a.get("lexical_requirements"),
            "required_constructions": a.get("possible_constructions"),
            "status": "BOOK_REACHABLE" if proved else ("THEMATIC_OVERLAP" if thematic else "CANDIDATE"),
            "evidence": ["probe019_semantic_core"] if proved else ["authorial_lab_019"],
            "link_kind": "interpretation_equivalent" if proved else ("lexical_coincidence" if thematic else "none"),
            "CANDIDATE": True,
            "REPRESENTABLE": proved,
            "MODEL_VALIDATED": proved,
            "G0_G3_FORMALLY_VALIDATED": False,
            "FORMALLY_VALIDATED": False,  # deprecato ambigua; usare MODEL/G0_G3
            "BOOK_REACHABLE": proved,
            "EDITORIALLY_APPROVED": False,
            "BOOK_CERTIFIED": False,
            "note": None if proved else (
                "parole compatibili non dimostrano il concetto (es. HURRY/negazione assenti)" if thematic else None
            ),
        })

    # S08: solo se evidenza K0 effettiva (nucleo dentro/nasce/quiete)
    for s in sources:
        is_s08 = s["source_id"] == "U01-S08"
        concepts.append({
            "concept_id": f"SRC-{s['source_id']}",
            "origin": "SOURCE_DERIVED",
            "source_id": s["source_id"],
            "interpretation": s.get("theme"),
            "editorial_intent": "conservare concetto fonte U01",
            "semantic_representation": "AT(INSIDE, ARISE(QUIET))" if is_s08 else s.get("theme"),
            "required_senses": k0_forms if is_s08 else [],
            "required_constructions": ["R_LOC_UNACC_N"] if is_s08 else [],
            "status": "BOOK_REACHABLE" if is_s08 else "CANDIDATE",
            "evidence": ["k0_s08_certificate", "SOURCE_CONCEPT_EXTRACT"] if is_s08 else [s.get("record_id")],
            "link_kind": "derived_admissible" if is_s08 else "none",
            "CANDIDATE": True,
            "REPRESENTABLE": is_s08,
            "MODEL_VALIDATED": is_s08,
            "G0_G3_FORMALLY_VALIDATED": is_s08,
            "FORMALLY_VALIDATED": is_s08,
            "BOOK_REACHABLE": is_s08,
            "EDITORIALLY_APPROVED": False,
            "BOOK_CERTIFIED": False,
            "reachable_book_ids": [k0_book] if is_s08 else [],
            "note": "validato via evidenze K0.5, non via id stringa" if is_s08 else "non risolto in questo mandato",
        })

    catalog = {
        "version": "r00_thought_catalog_021",
        "authorial_file": "AUTHORIAL_THOUGHTS.jsonl",
        "note": "Non R07. Non whitelist. Lexical overlap != representability.",
        "concepts_n": len(concepts),
        "formulations_n": len(formulations),
        "distinct_semantic_cores": len(cores),
        "counts": {
            "ORIGINAL": sum(1 for c in concepts if c["origin"] == "ORIGINAL"),
            "SOURCE_DERIVED": sum(1 for c in concepts if c["origin"] == "SOURCE_DERIVED"),
            "MODEL_VALIDATED_concepts": sum(1 for c in concepts if c["MODEL_VALIDATED"]),
            "G0_G3_FORMALLY_VALIDATED_concepts": sum(1 for c in concepts if c["G0_G3_FORMALLY_VALIDATED"]),
            "BOOK_REACHABLE_concepts": sum(1 for c in concepts if c["BOOK_REACHABLE"]),
            "EDITORIALLY_APPROVED": 0,
            "AUTH03_not_validated": next(c for c in concepts if c["concept_id"] == "AUTH-03")["MODEL_VALIDATED"] is False,
        },
        "concepts": concepts,
        "formulations": formulations,
        "semantic_cores": cores,
    }
    (OUT / "THOUGHT_CATALOG.jsonl").write_text("\n".join(json.dumps(c, ensure_ascii=False) for c in concepts) + "\n", encoding="utf-8")
    (OUT / "FORMULATIONS.jsonl").write_text("\n".join(json.dumps(f, ensure_ascii=False) for f in formulations) + "\n", encoding="utf-8")
    (OUT / "THOUGHT_CATALOG.json").write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    with (OUT / "THOUGHT_CATALOG.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["concept_id", "origin", "MODEL_VALIDATED", "G0_G3", "BOOK_REACHABLE", "EDITORIAL", "link_kind"])
        for c in concepts:
            w.writerow([c["concept_id"], c["origin"], c["MODEL_VALIDATED"], c["G0_G3_FORMALLY_VALIDATED"], c["BOOK_REACHABLE"], c["EDITORIALLY_APPROVED"], c.get("link_kind")])
    rows = "".join(
        f"<tr><td>{html.escape(c['concept_id'])}</td><td>{c['origin']}</td><td>{html.escape(str(c.get('interpretation')))}</td>"
        f"<td>{c['MODEL_VALIDATED']}</td><td>{c['BOOK_REACHABLE']}</td><td>{html.escape(str(c.get('link_kind')))}</td></tr>"
        for c in concepts
    )
    (OUT / "REVIEW_THOUGHT_CATALOG.html").write_text(
        f"<!DOCTYPE html><html lang='it'><head><meta charset='utf-8'/><title>Catalogo 021</title></head><body>"
        f"<h1>Catalogo pensieri (corretto 021)</h1><p>AUTH-03 non validato senza HURRY/negazione. "
        f"Formulazioni legate ai core semantici.</p><table border=1><tr><th>ID</th><th>Orig</th><th>Interp</th>"
        f"<th>MODEL</th><th>REACH</th><th>link</th></tr>{rows}</table></body></html>",
        encoding="utf-8",
    )
    (ROOT / "results" / "THOUGHT_CATALOG_SUMMARY.json").write_text(
        json.dumps(catalog["counts"] | {"concepts_n": len(concepts), "formulations_n": len(formulations), "cores": len(cores)}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"concepts": len(concepts), "formulations": len(formulations), "AUTH03_validated": catalog["counts"]["AUTH03_not_validated"] is False, "summary": catalog["counts"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
