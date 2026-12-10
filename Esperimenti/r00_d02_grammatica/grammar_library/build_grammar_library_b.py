"""GRAMMAR_LIBRARY D02-B con stati di verifica reali."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "GRAMMAR_LIBRARY_B.jsonl"

ROWS = [
    {
        "grammar_id": "FG-S-NP-VP",
        "grammar_version": "d02b_v1",
        "construction_type": "clause",
        "formal_rule": "S -> NP[NUM=?n,PER=?p] VP[NUM=?n,PER=?p]",
        "required_features": ["NUM", "PER"],
        "supported_domain": "Level A declaratives",
        "lexical_requirements": "Det/N/V in Morph-it + VALENCY",
        "constraints": ["full_span", "feature_unify"],
        "positive_examples": ["Il tempo cura le ferite", "Il silenzio cambia"],
        "negative_examples": ["La memoria curiamo ricordi", "Le strade nasce"],
        "parser_evidence": "FeatureEarleyChartParser",
        "generation_evidence": "generation/generate_batch.py",
        "independent_verification": "FG indipendente da PGF",
        "coverage": "IN_DOMAIN",
        "limitations": "Niente subordinate/relative",
        "status": "VERIFIED_IN_DOMAIN",
    },
    {
        "grammar_id": "FG-VP-V2-NP",
        "grammar_version": "d02b_v1",
        "construction_type": "vp_transitive",
        "formal_rule": "VP -> V[VAL=2] NP",
        "required_features": ["VAL=2"],
        "supported_domain": "curare,aprire,custodire",
        "lexical_requirements": "VALENCY table",
        "constraints": ["object_required"],
        "positive_examples": ["Il tempo cura ogni ferita"],
        "negative_examples": ["Il tempo cura", "Il tempo cura le ferite e"],
        "parser_evidence": "FG",
        "generation_evidence": "batch V2",
        "independent_verification": "mutations M06 M07",
        "coverage": "IN_DOMAIN",
        "limitations": "Valenze non inferite automaticamente",
        "status": "VERIFIED_IN_DOMAIN",
    },
    {
        "grammar_id": "FG-NP-DET-N",
        "grammar_version": "d02b_v1",
        "construction_type": "np",
        "formal_rule": "NP -> Det[GEN,NUM] N[GEN,NUM]",
        "required_features": ["GEN", "NUM"],
        "supported_domain": "articoli + ogni",
        "lexical_requirements": "DET_TABLE",
        "constraints": ["gender_number_unify"],
        "positive_examples": ["la memoria", "ogni ferita"],
        "negative_examples": ["il memoria", "la un"],
        "parser_evidence": "FG",
        "generation_evidence": "batch",
        "independent_verification": "mutations M03",
        "coverage": "IN_DOMAIN",
        "limitations": "Componente, non proposizione completa da sola",
        "status": "VERIFIED_IN_DOMAIN",
    },
    {
        "grammar_id": "GF-RGL-TRACEGEN",
        "grammar_version": "d02b_v1",
        "construction_type": "rgl_application",
        "formal_rule": "mkCl / mkNP / mkVP / BeschIta aprire_102",
        "required_features": ["RGL"],
        "supported_domain": "lessico TracegenGram",
        "lexical_requirements": "TracegenGramIta.gf",
        "constraints": ["pgf_compile"],
        "positive_examples": ["il tempo cura le ferite", "i sogni aprono strade nuove"],
        "negative_examples": ["il ogni tempo cura"],
        "parser_evidence": "GF parse",
        "generation_evidence": "linearize u1-u5",
        "independent_verification": "confronto con FG su overlap lessicale",
        "coverage": "PARTIAL",
        "limitations": "Ordine Agg RGL postnominale; lessico chiuso",
        "status": "TESTED",
    },
    {
        "grammar_id": "ARTICULATE-PREP",
        "grammar_version": "d02b_v1",
        "construction_type": "morphological",
        "formal_rule": "PREP_ART / ELISION tables",
        "required_features": [],
        "supported_domain": "preposizioni articolate + elisioni + inf+clitico verificato",
        "lexical_requirements": "articulate/decompose.py",
        "constraints": ["printed_form preserved"],
        "positive_examples": ["della", "nell'acqua", "ascoltarci"],
        "negative_examples": [],
        "parser_evidence": "decompose rules",
        "generation_evidence": "n/a",
        "independent_verification": "table-driven",
        "coverage": "PARTIAL",
        "limitations": "dimmelo/portaglielo non completi",
        "status": "IMPLEMENTED",
    },
]


def main() -> int:
    with OUT.open("w", encoding="utf-8") as f:
        for r in ROWS:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    verified = sum(1 for r in ROWS if r["status"] == "VERIFIED_IN_DOMAIN")
    print(json.dumps({"n": len(ROWS), "verified_in_domain": verified}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
