"""Mapping Morph-it tag -> campi morphology.* (perdite esplicite)."""
from __future__ import annotations


def parse_morphit_tag(tag: str) -> dict:
    """Estrae tratti OBSERVED dove mappabili; altrimenti nessuna invenzione."""
    t = tag or ""
    out = {
        "morphology.xpos": t,
        "mapping_loss": [],
    }
    if t.startswith("NOUN"):
        out["morphology.upos"] = "NOUN"
        if "-F" in t:
            out["morphology.gender"] = "Fem"
        elif "-M" in t:
            out["morphology.gender"] = "Masc"
        if t.endswith(":s") or "+s" in t or t.endswith("s"):
            # Morph-it NOUN-F:s
            if ":s" in t or t.endswith(":s"):
                out["morphology.number"] = "Sing"
            if ":p" in t:
                out["morphology.number"] = "Plur"
    elif t.startswith("VER:"):
        out["morphology.upos"] = "VERB"
        parts = t.split("+")
        mood = None
        if "impr" in t:
            mood = "Imp"
            out["morphology.verb_form"] = "Fin"
        elif "ind" in t:
            mood = "Ind"
            out["morphology.verb_form"] = "Fin"
        elif "inf" in t:
            out["morphology.verb_form"] = "Inf"
        elif "ger" in t:
            out["morphology.verb_form"] = "Ger"
        elif "part" in t:
            out["morphology.verb_form"] = "Part"
        if mood:
            out["morphology.mood"] = mood
        if "pres" in t:
            out["morphology.tense"] = "Pres"
        for p in parts:
            if p in {"1", "2", "3"}:
                out["morphology.person"] = int(p)
            if p == "s":
                out["morphology.number"] = "Sing"
            if p == "p":
                out["morphology.number"] = "Plur"
    elif t.startswith("ADJ"):
        out["morphology.upos"] = "ADJ"
    elif t.startswith("ADV"):
        out["morphology.upos"] = "ADV"
    elif t.startswith("DET") or t.startswith("ART"):
        out["morphology.upos"] = "DET"
    elif t.startswith("PRE"):
        out["morphology.upos"] = "ADP"
    elif t.startswith("PRO"):
        out["morphology.upos"] = "PRON"
    else:
        out["mapping_loss"].append("upos_unmapped")
    return out
