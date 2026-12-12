"""Mapping Morph-it tag -> campi morphology.* (perdite esplicite; no invenzioni)."""
from __future__ import annotations


def parse_morphit_tag(tag: str) -> dict:
    """Estrae tratti OBSERVED dove mappabili; altrimenti nessuna invenzione."""
    t = tag or ""
    out: dict = {
        "morphology.xpos": t,
        "mapping_loss": [],
    }
    if t.startswith("NOUN"):
        out["morphology.upos"] = "NOUN"
        if "-F" in t:
            out["morphology.gender"] = "Fem"
        elif "-M" in t:
            out["morphology.gender"] = "Masc"
        if ":s" in t:
            out["morphology.number"] = "Sing"
        if ":p" in t:
            out["morphology.number"] = "Plur"
    elif t.startswith("VER:") or t.startswith("AUX:"):
        out["morphology.upos"] = "AUX" if t.startswith("AUX:") else "VERB"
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
        clit = [
            c
            for c in (
                "lo",
                "la",
                "li",
                "le",
                "mi",
                "ti",
                "si",
                "ci",
                "vi",
                "ne",
                "gli",
                "glielo",
                "sene",
            )
            if f"+{c}" in t or t.endswith(f"+{c}")
        ]
        if clit:
            out["morphology.reflexive"] = "si" in clit
            out["syntax.clitic_compatibility"] = clit
        for p in parts:
            if p in {"1", "2", "3"}:
                out["morphology.person"] = int(p)
            if p == "s":
                out["morphology.number"] = "Sing"
            if p == "p":
                out["morphology.number"] = "Plur"
    elif t.startswith("ADJ"):
        out["morphology.upos"] = "ADJ"
        if "-F" in t:
            out["morphology.gender"] = "Fem"
        elif "-M" in t:
            out["morphology.gender"] = "Masc"
        if ":s" in t:
            out["morphology.number"] = "Sing"
        if ":p" in t:
            out["morphology.number"] = "Plur"
        tl = t.lower()
        if "sup" in tl:
            out["morphology.degree"] = "Sup"
        elif "comp" in tl:
            out["morphology.degree"] = "Cmp"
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
