"""Lessico feature dinamico da Morph-it + parole funzionali chiuse."""
from __future__ import annotations

# Determinanti chiusi (tabella funzionale generale)
DET_TABLE = {
    "il": ("Masc", "Sg", "Def"),
    "lo": ("Masc", "Sg", "Def"),
    "la": ("Fem", "Sg", "Def"),
    "i": ("Masc", "Pl", "Def"),
    "gli": ("Masc", "Pl", "Def"),
    "le": ("Fem", "Pl", "Def"),
    "un": ("Masc", "Sg", "Indef"),
    "uno": ("Masc", "Sg", "Indef"),
    "una": ("Fem", "Sg", "Indef"),
    "ogni": ("UNKNOWN", "Sg", "Quant"),
    "questo": ("Masc", "Sg", "Dem"),
    "questa": ("Fem", "Sg", "Dem"),
    "questi": ("Masc", "Pl", "Dem"),
    "queste": ("Fem", "Pl", "Dem"),
}

# Valenze documentate nel dominio Level A (non inferite dalla sola morfologia)
VALENCY = {
    "curare": "2",
    "aprire": "2",
    "custodire": "2",
    "cambiare": "1",
    "nascere": "1",
    "pesare": "1",
}


def _esc(w: str) -> str:
    return w.replace("\\", "\\\\").replace('"', '\\"')


def lexicon_lines_for_token(surface: str, readings: list[dict]) -> list[str]:
    w = surface.casefold()
    lines: list[str] = []
    seen = set()
    if w in DET_TABLE:
        g, n, d = DET_TABLE[w]
        if g == "UNKNOWN":
            for gg in ("Masc", "Fem"):
                key = ("Det", gg, n, d)
                if key not in seen:
                    lines.append(f'Det[GEN={gg},NUM={n},DEF={d}] -> "{_esc(w)}"')
                    seen.add(key)
        else:
            lines.append(f'Det[GEN={g},NUM={n},DEF={d}] -> "{_esc(w)}"')
        return lines

    for r in readings:
        cat = r.get("CATEGORY")
        if cat == "N":
            g = r.get("GENDER", "UNKNOWN")
            n = r.get("NUMBER", "UNKNOWN")
            if g == "UNKNOWN" or n == "UNKNOWN":
                continue
            key = ("N", g, n, r.get("LEMMA"))
            if key in seen:
                continue
            seen.add(key)
            lines.append(f'N[GEN={g},NUM={n}] -> "{_esc(w)}"')
        elif cat == "A":
            g = r.get("GENDER", "UNKNOWN")
            n = r.get("NUMBER", "UNKNOWN")
            if g == "UNKNOWN" or n == "UNKNOWN":
                continue
            key = ("A", g, n)
            if key in seen:
                continue
            seen.add(key)
            lines.append(f'A[GEN={g},NUM={n}] -> "{_esc(w)}"')
        elif cat == "V" and r.get("VERB_FORM") == "FIN":
            num = r.get("NUMBER", "UNKNOWN")
            per = r.get("PERSON", "UNKNOWN")
            if num == "UNKNOWN" or per == "UNKNOWN":
                continue
            lemma = (r.get("LEMMA") or "").casefold()
            val = VALENCY.get(lemma)
            if val is None:
                # verbo morfologicamente noto ma fuori valenza documentata:
                # NON emettere produzione -> contribuisce a OUT_OF_DOMAIN se unico
                continue
            key = ("V", num, per, val, lemma)
            if key in seen:
                continue
            seen.add(key)
            lines.append(f'V[NUM={num},PER={per},VAL={val}] -> "{_esc(w)}"')
        elif cat == "Conj" and w in {"e", "o", "ma"}:
            key = ("Conj", w)
            if key not in seen:
                lines.append(f'Conj -> "{_esc(w)}"')
                seen.add(key)
    return lines


RULES_CORE = """
## Tracegen FG Level A
S -> NP[NUM=?n,PER=?p] VP[NUM=?n,PER=?p]
VP[NUM=?n,PER=?p] -> V[NUM=?n,PER=?p,VAL=1]
VP[NUM=?n,PER=?p] -> V[NUM=?n,PER=?p,VAL=2] NP
NP[NUM=?n,GEN=?g,PER=3] -> Det[NUM=?n,GEN=?g] N[NUM=?n,GEN=?g]
NP[NUM=?n,GEN=?g,PER=3] -> Det[NUM=?n,GEN=?g] A[NUM=?n,GEN=?g] N[NUM=?n,GEN=?g]
NP[NUM=?n,GEN=?g,PER=3] -> Det[NUM=?n,GEN=?g] N[NUM=?n,GEN=?g] A[NUM=?n,GEN=?g]
NP[NUM=?n,GEN=?g,PER=3] -> A[NUM=?n,GEN=?g] N[NUM=?n,GEN=?g]
NP[NUM=?n,GEN=?g,PER=3] -> N[NUM=?n,GEN=?g]
"""
