"""Parser strutturato dei tag Morph-it! 0.4.8 (Baroni/Zanchetta)."""
from __future__ import annotations

from typing import Any


def parse_morph_tag(tag: str | None) -> dict[str, Any]:
    """
    Derivazionali UPPER dash-separated prima di ':';
    inflessionali lower plus-separated dopo ':'.
    Esempi: VER:ind+pres+2+s | ADJ:pos+f+p | NOUN-F:p | ADV
    """
    raw = (tag or "").strip()
    if not raw:
        return {"raw": "", "pos": None, "deriv": [], "infl": [], "ok": False}
    if ":" in raw:
        left, right = raw.split(":", 1)
        infl = [x for x in right.split("+") if x]
    else:
        left, infl = raw, []
    deriv = [x for x in left.split("-") if x]
    pos = deriv[0] if deriv else None
    feats: dict[str, Any] = {
        "raw": raw,
        "pos": pos,
        "deriv": deriv,
        "infl": infl,
        "ok": True,
    }
    if pos == "VER":
        # mood+tense+person+number[+clitics...]
        if len(infl) >= 1:
            feats["mood"] = infl[0]
        if len(infl) >= 2:
            feats["tense"] = infl[1]
        if len(infl) >= 3:
            feats["person"] = infl[2]
        if len(infl) >= 4:
            feats["number"] = infl[3]
        if len(infl) > 4:
            feats["clitics"] = infl[4:]
    elif pos == "ADJ":
        if len(infl) >= 1:
            feats["degree"] = infl[0]
        if len(infl) >= 2:
            feats["gender"] = infl[1]
        if len(infl) >= 3:
            feats["number"] = infl[2]
    elif pos and pos.startswith("NOUN"):
        # NOUN-F / NOUN-M
        if len(deriv) >= 2:
            feats["gender"] = deriv[1].lower()
        if infl:
            feats["number"] = infl[0]
    return feats


def reading_matches_spec(tag: str | None, spec: dict[str, Any]) -> bool:
    """Confronta lettura strutturata con specifica di ruolo (non sola sottostringa)."""
    p = parse_morph_tag(tag)
    if not p.get("ok"):
        return False
    want_pos = spec.get("pos")
    if want_pos:
        if want_pos == "NOUN-F":
            if p.get("pos") != "NOUN" or "F" not in (p.get("deriv") or []):
                return False
        elif want_pos == "NOUN-M":
            if p.get("pos") != "NOUN" or "M" not in (p.get("deriv") or []):
                return False
        elif p.get("pos") != want_pos:
            return False
    for key in ("mood", "tense", "person", "number", "gender", "degree"):
        if key in spec and spec[key] is not None:
            if p.get(key) != spec[key]:
                return False
    # clitici: per S00 richiediamo assenza se forbid_clitics
    if spec.get("forbid_clitics") and p.get("clitics"):
        return False
    return True


# Specifiche ruolo famiglia S00 (strutturate)
ROLE_SPECS: dict[str, dict[str, Any]] = {
    "square": {
        "pos": "VER",
        "mood": "ind",
        "tense": "pres",
        "person": "2",
        "number": "s",
        "forbid_clitics": True,
        "label": "V.ind.pres.2s",
    },
    "triangle": {"pos": "ADV", "label": "ADV"},
    "rhombus": {
        "pos": "ADJ",
        "degree": "pos",
        "gender": "f",
        "number": "p",
        "label": "ADJ.pos.f.p",
    },
    "circle": {"pos": "NOUN-F", "number": "p", "label": "NOUN-F.p"},
}


def sql_patterns_for_role(symbol: str) -> list[str]:
    """Pattern SQL LIKE candidati (prefiltro); verifica strutturale dopo."""
    if symbol == "square":
        return ["VER:ind+pres+2+s"]
    if symbol == "triangle":
        return ["ADV"]
    if symbol == "rhombus":
        return ["ADJ:pos+f+p"]
    if symbol == "circle":
        return ["NOUN-F:p"]
    return []
