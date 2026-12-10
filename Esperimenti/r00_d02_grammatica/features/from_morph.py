"""Bridge Morph-it! -> feature structures versionate."""
from __future__ import annotations

import re
from typing import Any


VERSION = "feat_v1"


def parse_ver_tag(raw: str) -> dict[str, Any]:
    raw = str(raw)
    feats: dict[str, Any] = {
        "CATEGORY": "V",
        "TENSE": "UNKNOWN",
        "MOOD": "UNKNOWN",
        "PERSON": "UNKNOWN",
        "NUMBER": "UNKNOWN",
        "VERB_FORM": "UNKNOWN",
        "VALENCY": "UNKNOWN",
    }
    if "inf" in raw:
        feats["VERB_FORM"] = "INF"
        return feats
    if "ger" in raw:
        feats["VERB_FORM"] = "GER"
        return feats
    feats["VERB_FORM"] = "FIN"
    if "ind" in raw:
        feats["MOOD"] = "IND"
    if "pres" in raw:
        feats["TENSE"] = "PRES"
    m = re.search(r"\+(\d)\+([sp])", raw)
    if m:
        feats["PERSON"] = m.group(1)
        feats["NUMBER"] = "Sg" if m.group(2) == "s" else "Pl"
    return feats


def morph_entry_to_feats(entry: dict) -> dict[str, Any]:
    pos = entry.get("pos") or "UNK"
    raw = str(entry.get("raw", ""))
    lemma = entry.get("lemma")
    base = {
        "LEMMA": lemma,
        "GENDER": "UNKNOWN",
        "NUMBER": "UNKNOWN",
        "PERSON": "N/A",
        "TENSE": "N/A",
        "MOOD": "N/A",
        "VERB_FORM": "N/A",
        "DEFINITENESS": "N/A",
        "VALENCY": "N/A",
        "POLARITY": "N/A",
        "RAW": raw,
        "FEATURE_VERSION": VERSION,
    }
    if pos == "NOUN":
        base["CATEGORY"] = "N"
        g = entry.get("gender")
        n = entry.get("number")
        base["GENDER"] = "Masc" if g == "m" else ("Fem" if g == "f" else "UNKNOWN")
        base["NUMBER"] = "Sg" if n == "s" else ("Pl" if n == "p" else "UNKNOWN")
        return base
    if pos == "ADJ":
        base["CATEGORY"] = "A"
        # Morph-it ADJ:pos+f+s etc.
        if "+f+" in raw or raw.endswith("+f"):
            base["GENDER"] = "Fem"
        elif "+m+" in raw or ":m" in raw:
            base["GENDER"] = "Masc"
        if "+p" in raw or raw.endswith(":p"):
            base["NUMBER"] = "Pl"
        elif "+s" in raw or raw.endswith(":s"):
            base["NUMBER"] = "Sg"
        return base
    if pos in {"VER", "AUX"} or raw.startswith("VER"):
        vf = parse_ver_tag(raw)
        base.update(vf)
        base["LEMMA"] = lemma
        return base
    if pos == "DET" or raw.startswith("ART"):
        base["CATEGORY"] = "Det"
        g = entry.get("gender")
        n = entry.get("number")
        base["GENDER"] = "Masc" if g == "m" else ("Fem" if g == "f" else "UNKNOWN")
        base["NUMBER"] = "Sg" if n == "s" else ("Pl" if n == "p" else "UNKNOWN")
        base["DEFINITENESS"] = "Def" if raw.startswith("ART") or "def" in raw.lower() else "UNKNOWN"
        return base
    if pos == "PRE":
        base["CATEGORY"] = "P"
        return base
    if pos == "CON":
        base["CATEGORY"] = "Conj"
        return base
    if pos == "ADV":
        base["CATEGORY"] = "Adv"
        return base
    if pos == "PRO":
        base["CATEGORY"] = "Pron"
        return base
    base["CATEGORY"] = "UNK"
    return base


def readings_from_token(tok: dict) -> list[dict]:
    out = []
    for e in tok.get("analyses") or []:
        out.append(morph_entry_to_feats(e))
    return out
