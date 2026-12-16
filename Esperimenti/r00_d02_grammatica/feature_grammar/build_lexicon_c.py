"""Lessico FG D02-C: valenze multiple + categorie estese."""
from __future__ import annotations

from valency.loader import categories_for_lemma

DET_TABLE = {
    "il": ("Masc", "Sg", "Def"),
    "lo": ("Masc", "Sg", "Def"),
    "la": ("Fem", "Sg", "Def"),
    "l'": ("UNKNOWN", "Sg", "Def"),
    "i": ("Masc", "Pl", "Def"),
    "gli": ("Masc", "Pl", "Def"),
    "le": ("Fem", "Pl", "Def"),
    "un": ("Masc", "Sg", "Indef"),
    "uno": ("Masc", "Sg", "Indef"),
    "una": ("Fem", "Sg", "Indef"),
    "un'": ("Fem", "Sg", "Indef"),
    "ogni": ("UNKNOWN", "Sg", "Quant"),
}

PREP_ART = {
    "nel": ("in", "Masc", "Sg"),
    "nella": ("in", "Fem", "Sg"),
    "nelle": ("in", "Fem", "Pl"),
    "del": ("di", "Masc", "Sg"),
    "della": ("di", "Fem", "Sg"),
    "delle": ("di", "Fem", "Pl"),
}


def _esc(w: str) -> str:
    return w.replace("\\", "\\\\").replace('"', '\\"')


def lexicon_lines_for_token(surface: str, readings: list[dict]) -> list[str]:
    w = surface.casefold()
    lines, seen = [], set()
    if w in DET_TABLE:
        g, n, d = DET_TABLE[w]
        gens = ("Masc", "Fem") if g == "UNKNOWN" else (g,)
        for gg in gens:
            key = ("Det", gg, n, d, w)
            if key not in seen:
                lines.append(f'Det[GEN={gg},NUM={n},DEF={d}] -> "{_esc(w)}"')
                seen.add(key)
        return lines
    if w in PREP_ART:
        prep, g, n = PREP_ART[w]
        lines.append(f'PArt[GEN={g},NUM={n},PREP={prep}] -> "{_esc(w)}"')
        return lines
    if w in {"di", "in", "a", "da", "su", "con", "senza"}:
        lines.append(f'Prep -> "{_esc(w)}"')
        return lines
    if w == "non":
        lines.append(f'Neg -> "{_esc(w)}"')
        return lines
    if w in {"ma", "e", "o"}:
        lines.append(f'Conj -> "{_esc(w)}"')
        return lines
    if w in {"ciò", "cio", "che", "qualcosa", "tutto"}:
        # pro-forms minimali CNL
        if w in {"ciò", "cio"}:
            lines.append(f'Pro[NUM=Sg,PER=3] -> "{_esc(w)}"')
        elif w == "che":
            lines.append(f'Rel -> "{_esc(w)}"')
        else:
            lines.append(f'Pro[NUM=Sg,PER=3] -> "{_esc(w)}"')
        return lines

    for r in readings:
        cat = r.get("CATEGORY")
        if cat == "N":
            g, n = r.get("GENDER"), r.get("NUMBER")
            if g in (None, "UNKNOWN") or n in (None, "UNKNOWN"):
                continue
            key = ("N", g, n, r.get("LEMMA"))
            if key in seen:
                continue
            seen.add(key)
            lines.append(f'N[GEN={g},NUM={n}] -> "{_esc(w)}"')
        elif cat == "A":
            g, n = r.get("GENDER"), r.get("NUMBER")
            if g in (None, "UNKNOWN") or n in (None, "UNKNOWN"):
                continue
            key = ("A", g, n)
            if key in seen:
                continue
            seen.add(key)
            lines.append(f'A[GEN={g},NUM={n}] -> "{_esc(w)}"')
        elif cat == "V" and r.get("VERB_FORM") == "FIN":
            num, per = r.get("NUMBER"), r.get("PERSON")
            if num in (None, "UNKNOWN") or per in (None, "UNKNOWN"):
                continue
            lemma = (r.get("LEMMA") or "").casefold()
            cats = categories_for_lemma(lemma)
            if not cats:
                continue
            for c in cats:
                if c == "V1":
                    key = ("V1", num, per, lemma)
                    if key not in seen:
                        lines.append(f'V1[NUM={num},PER={per}] -> "{_esc(w)}"')
                        seen.add(key)
                elif c == "V2":
                    key = ("V2", num, per, lemma)
                    if key not in seen:
                        lines.append(f'V2[NUM={num},PER={per}] -> "{_esc(w)}"')
                        seen.add(key)
                elif c == "V1_PP":
                    key = ("V1PP", num, per, lemma)
                    if key not in seen:
                        lines.append(f'V1PP[NUM={num},PER={per}] -> "{_esc(w)}"')
                        seen.add(key)
                elif c == "COP":
                    key = ("COP", num, per, lemma)
                    if key not in seen:
                        lines.append(f'COP[NUM={num},PER={per}] -> "{_esc(w)}"')
                        seen.add(key)
                elif c == "MOD_INF":
                    key = ("MOD", num, per, lemma)
                    if key not in seen:
                        lines.append(f'MOD[NUM={num},PER={per}] -> "{_esc(w)}"')
                        seen.add(key)
        elif cat == "V" and r.get("VERB_FORM") == "INF":
            lemma = (r.get("LEMMA") or "").casefold()
            cats = categories_for_lemma(lemma) or {"V1", "V2"}
            if "V1" in cats or "V2" in cats or "MOD_INF" in cats:
                key = ("INF", lemma)
                if key not in seen:
                    lines.append(f'Inf -> "{_esc(w)}"')
                    seen.add(key)
    return lines


RULES_CORE = """
## Tracegen CNL D02-C
S -> NP[NUM=?n,PER=?p] VP[NUM=?n,PER=?p]
S -> Neg NP[NUM=?n,PER=?p] VP[NUM=?n,PER=?p]
S -> NP[NUM=?n,PER=?p] COP[NUM=?n,PER=?p] NP
S -> NP[NUM=?n,PER=?p] COP[NUM=?n,PER=?p] AP[GEN=?g,NUM=?n]
S -> NP[NUM=?n,PER=?p] MOD[NUM=?n,PER=?p] Inf
S -> MOD[NUM=?n,PER=?p] Inf
S -> Pro[NUM=?n,PER=?p] Rel VP[NUM=?n,PER=?p]
S -> S Conj S
VP[NUM=?n,PER=?p] -> V1[NUM=?n,PER=?p]
VP[NUM=?n,PER=?p] -> V2[NUM=?n,PER=?p] NP
VP[NUM=?n,PER=?p] -> V1PP[NUM=?n,PER=?p] PP
PP -> Prep NP
PP -> PArt[GEN=?g,NUM=?m] N[GEN=?g,NUM=?m]
NP[NUM=?n,GEN=?g,PER=3] -> Det[NUM=?n,GEN=?g] N[NUM=?n,GEN=?g]
NP[NUM=?n,GEN=?g,PER=3] -> Det[NUM=?n,GEN=?g] A[NUM=?n,GEN=?g] N[NUM=?n,GEN=?g]
NP[NUM=?n,GEN=?g,PER=3] -> Det[NUM=?n,GEN=?g] N[NUM=?n,GEN=?g] A[NUM=?n,GEN=?g]
NP[NUM=?n,GEN=?g,PER=3] -> Det[NUM=?n,GEN=?g] N[NUM=?n,GEN=?g] PP
NP[NUM=?n,GEN=?g,PER=3] -> A[NUM=?n,GEN=?g] N[NUM=?n,GEN=?g]
NP[NUM=?n,GEN=?g,PER=3] -> N[NUM=?n,GEN=?g]
NP[NUM=Sg,GEN=Masc,PER=3] -> Pro[NUM=Sg,PER=3]
AP[GEN=?g,NUM=?n] -> A[GEN=?g,NUM=?n]
"""
