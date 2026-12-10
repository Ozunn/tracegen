"""GRAMMAR_LIBRARY sperimentale D02."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "GRAMMAR_LIBRARY.jsonl"


CONSTRUCTIONS = [
    {
        "grammar_id": "G-DECL-NP-V2-NP",
        "version": "d02_v1",
        "description": "Dichiarativa: soggetto NP + verbo transitivo + oggetto NP",
        "categories": ["NP", "V2", "NP", "Cl", "S", "Utt"],
        "features": ["Num", "Gen", "Pers"],
        "constraints": ["accordo Det-N nel soggetto", "accordo S-V nel dominio supportato"],
        "positive_examples": ["Il tempo cura le ferite.", "La memoria custodisce ricordi."],
        "negative_examples": ["Il memoria custodisce ricordi.", "il tempo cura insegna"],
        "abstract_tree": "UtterS (UseCl (PredNPVP (DetCN theSg_Det (UseN N)) (ComplV2 V2 (DetCN Det (UseN N)))))",
        "provenance": "GF RGL SyntaxIta",
        "verification_status": "VERIFIED_IN_DOMAIN",
        "limits": "Lessico controllato; non copre tutta l'italiano",
    },
    {
        "grammar_id": "G-DECL-NP-V",
        "version": "d02_v1",
        "description": "Dichiarativa intransitiva: NP + V",
        "categories": ["NP", "V", "Cl"],
        "features": ["Num"],
        "constraints": ["soggetto espresso"],
        "positive_examples": ["Il silenzio cambia.", "ogni distanza nasce"],
        "negative_examples": ["il tempo silenzio"],
        "abstract_tree": "UtterS (UseCl (PredNPVP NP (UseV V)))",
        "provenance": "GF RGL",
        "verification_status": "VERIFIED_IN_DOMAIN",
        "limits": "Niente soggetto sottinteso in questa versione",
    },
    {
        "grammar_id": "G-ADJ-CN",
        "version": "d02_v1",
        "description": "CN modificato da aggettivo",
        "categories": ["AP", "CN"],
        "features": ["Gen", "Num"],
        "constraints": ["accordo A-N"],
        "positive_examples": ["nuove strade"],
        "negative_examples": [],
        "abstract_tree": "AdjCN (UseA A) (UseN N)",
        "provenance": "GF RGL",
        "verification_status": "PARTIAL",
        "limits": "Ordine linearizzato RGL puo' differire dall'ordine poetico",
    },
    {
        "grammar_id": "G-NEG-PATTERN",
        "version": "d02_v1",
        "description": "Negazione lessicale in fixture letterarie (non ancora GF NegCl completo)",
        "categories": ["Adv", "Cl"],
        "features": [],
        "constraints": ["presenza di 'non'"],
        "positive_examples": ["Non tutto cio che perdiamo ci appartiene."],
        "negative_examples": [],
        "abstract_tree": "HYPOTHETICAL",
        "provenance": "fixture originale",
        "verification_status": "HYPOTHETICAL",
        "limits": "Non compilata in TracegenGramIta in questo ciclo",
    },
    {
        "grammar_id": "G-ARTICOLATE-OCC",
        "version": "d02_v1",
        "description": "Occorrenza stampabile con componenti morfologici (nell'acqua)",
        "categories": ["printed_form", "syntactic_words"],
        "features": ["PRE", "DET", "NOUN"],
        "constraints": ["PARTIAL_COMPONENTS se solo un frammento e' noto"],
        "positive_examples": ["nell'acqua", "l'anima", "ascoltarci"],
        "negative_examples": [],
        "abstract_tree": "occurrence -> components[]",
        "provenance": "Tracegen_core.morph + UD-inspired",
        "verification_status": "VERIFIED_MORPH",
        "limits": "Niente espansione materiale della traccia del lettore",
    },
]


def main() -> int:
    with OUT.open("w", encoding="utf-8") as f:
        for c in CONSTRUCTIONS:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    (ROOT.parent / "results" / "GRAMMAR_LIBRARY_SUMMARY.json").write_text(
        json.dumps({"n": len(CONSTRUCTIONS), "ids": [c["grammar_id"] for c in CONSTRUCTIONS]}, indent=2)
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"n": len(CONSTRUCTIONS)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
