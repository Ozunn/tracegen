"""Modello occorrenza stampabile vs componenti sintattiche (D02-C)."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / "results" / "OCCURRENCE_MODEL.jsonl"

# Esempi documentali: una sola unita' selezionabile, piu' componenti interne
EXAMPLES = [
    {
        "printed_form": "nell'acqua",
        "occurrence_id": "occ:nell_acqua",
        "orthographic_token": "nell'acqua",
        "syntactic_words": [
            {"form": "in", "upos": "ADP", "lemma": "in"},
            {"form": "la", "upos": "DET", "lemma": "la"},
            {"form": "acqua", "upos": "NOUN", "lemma": "acqua", "feats": "Gender=Fem|Number=Sing"},
        ],
        "morphological_components": ["PRE+ART+NOUN"],
        "alternative_analyses": [],
        "status_if_partial": "PARTIAL_COMPONENTS",
        "note": "Traccia lettore resta 'nell'acqua'; decomposizione interna al modello",
    },
    {
        "printed_form": "della",
        "occurrence_id": "occ:della",
        "orthographic_token": "della",
        "syntactic_words": [
            {"form": "di", "upos": "ADP", "lemma": "di"},
            {"form": "la", "upos": "DET", "lemma": "la"},
        ],
        "morphological_components": ["PRE+ART"],
        "alternative_analyses": [],
        "status_if_partial": "PARTIAL_COMPONENTS",
        "note": "Articolo preposizionale",
    },
    {
        "printed_form": "l'anima",
        "occurrence_id": "occ:l_anima",
        "orthographic_token": "l'anima",
        "syntactic_words": [
            {"form": "l'", "upos": "DET", "lemma": "il"},
            {"form": "anima", "upos": "NOUN", "lemma": "anima", "feats": "Gender=Fem|Number=Sing"},
        ],
        "morphological_components": ["DET+NOUN"],
        "alternative_analyses": [],
        "status_if_partial": "PARTIAL_COMPONENTS",
        "note": "Elisione",
    },
    {
        "printed_form": "ascoltarci",
        "occurrence_id": "occ:ascoltarci",
        "orthographic_token": "ascoltarci",
        "syntactic_words": [
            {"form": "ascoltare", "upos": "VERB", "lemma": "ascoltare", "feats": "VerbForm=Inf"},
            {"form": "ci", "upos": "PRON", "lemma": "ci", "feats": "Clitic=Yes"},
        ],
        "morphological_components": ["V_INF+CLITIC"],
        "alternative_analyses": [],
        "status_if_partial": "PARTIAL_COMPONENTS",
        "note": "Infinito + clitico; non KNOWN se solo un frammento e' riconosciuto",
    },
    {
        "printed_form": "cura",
        "occurrence_id": "occ:cura",
        "orthographic_token": "cura",
        "syntactic_words": [{"form": "cura", "upos": "NOUN|VERB", "lemma": "cura|curare"}],
        "morphological_components": ["AMBIGUOUS"],
        "alternative_analyses": [
            {"upos": "NOUN", "lemma": "cura", "feats": "Gender=Fem|Number=Sing"},
            {"upos": "VERB", "lemma": "curare", "feats": "Mood=Ind|Number=Sing|Person=3|Tense=Pres"},
        ],
        "status_if_partial": "AMBIGUOUS",
        "note": "Funzione emergente dal contesto della sequenza, non dalla prima lettura",
    },
]


def analyze_printed(form: str) -> dict:
    f = form.casefold().strip()
    for ex in EXAMPLES:
        if ex["printed_form"].casefold() == f:
            return ex
    # heuristic articulate
    m = re.match(r"^(nell|dell|all|sull|coll)'(.+)$", f)
    if m:
        return {
            "printed_form": form,
            "occurrence_id": f"occ:auto:{f}",
            "orthographic_token": form,
            "syntactic_words": "HYPOTHETICAL_DECOMPOSITION",
            "status": "UNKNOWN",
            "note": "Pattern articolato riconosciuto; analisi completa richiede lessico",
        }
    return {"printed_form": form, "status": "UNKNOWN"}


def main() -> int:
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open("w", encoding="utf-8") as f:
        for ex in EXAMPLES:
            f.write(json.dumps(ex, ensure_ascii=False) + "\n")
    print(json.dumps({"n": len(EXAMPLES)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
