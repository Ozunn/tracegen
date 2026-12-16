"""Allomorfia articoli italiani — registro contemporaneo Tracegen CNL."""
from __future__ import annotations

import unicodedata


def onset_class(word: str) -> str:
    """Classifica l'attacco della parola successiva (non del lemma lontano)."""
    w = unicodedata.normalize("NFC", word.casefold().lstrip())
    if not w:
        return "EMPTY"
    if w.startswith(("l'", "un'", "d'", "nell'", "dell'", "all'", "sull'")):
        return "ELIDED"
    ch = w[0]
    if ch in "aeiouàèéìòù":
        return "VOWEL"
    if ch in "yz":
        return "Y_Z"
    if w.startswith("gn") or w.startswith("ps") or w.startswith("pn") or w.startswith("x"):
        return "SPECIAL_CLUSTER"
    if ch == "s" and len(w) > 1 and w[1] not in "aeiouàèéìòùh":
        return "S_IMPURE"
    if ch == "i" and len(w) > 1 and w[1] in "aeouàèòù":
        return "I_SEMIVOWEL"
    return "CONSONANT"


def allowed_def_m_sg(onset: str) -> set[str]:
    if onset == "VOWEL":
        return {"l'"}
    if onset in {"S_IMPURE", "Y_Z", "SPECIAL_CLUSTER", "I_SEMIVOWEL"}:
        return {"lo"}
    return {"il"}


def allowed_def_m_pl(onset: str) -> set[str]:
    if onset == "VOWEL" or onset in {"S_IMPURE", "Y_Z", "SPECIAL_CLUSTER", "I_SEMIVOWEL"}:
        return {"gli"}
    return {"i"}


def allowed_def_f_sg(onset: str) -> set[str]:
    # registro Tracegen: elisione femminile ammessa ma non obbligatoria davanti a vocale
    if onset == "VOWEL":
        return {"la", "l'"}
    return {"la"}


def allowed_def_f_pl(_onset: str) -> set[str]:
    return {"le"}


def allowed_indef_m_sg(onset: str) -> set[str]:
    if onset in {"S_IMPURE", "Y_Z", "SPECIAL_CLUSTER", "I_SEMIVOWEL"}:
        return {"uno"}
    return {"un"}


def allowed_indef_f_sg(onset: str) -> set[str]:
    if onset == "VOWEL":
        return {"una", "un'"}
    return {"una"}


def det_compatible(det: str, next_word: str, gender: str, number: str) -> bool:
    """True se la forma del determinante e' ammissibile prima di next_word."""
    d = det.casefold()
    onset = onset_class(next_word)
    if d == "ogni":
        return number == "Sg"
    if gender == "Masc" and number == "Sg":
        if d in {"il", "lo", "l'"}:
            return d in allowed_def_m_sg(onset)
        if d in {"un", "uno"}:
            return d in allowed_indef_m_sg(onset)
    if gender == "Masc" and number == "Pl":
        if d in {"i", "gli"}:
            return d in allowed_def_m_pl(onset)
    if gender == "Fem" and number == "Sg":
        if d in {"la", "l'"}:
            return d in allowed_def_f_sg(onset)
        if d in {"una", "un'"}:
            return d in allowed_indef_f_sg(onset)
    if gender == "Fem" and number == "Pl":
        if d == "le":
            return True
    return False


def check_det_sequence(words: list[str], feats_by_word: dict) -> list[dict]:
    """Controlla ogni Det seguito dalla parola immediatamente successiva."""
    issues = []
    dets = {"il", "lo", "la", "l'", "i", "gli", "le", "un", "uno", "una", "un'", "ogni"}
    for i, w in enumerate(words):
        if w.casefold() not in dets:
            continue
        if i + 1 >= len(words):
            issues.append({"type": "DET_NO_FOLLOWER", "det": w})
            continue
        nxt = words[i + 1]
        # stima genere/numero dal lessico morfologico del follower se N/A
        readings = feats_by_word.get(nxt.casefold(), [])
        nouns = [r for r in readings if r.get("CATEGORY") == "N"]
        adjs = [r for r in readings if r.get("CATEGORY") == "A"]
        targets = nouns or adjs
        if not targets:
            # follower morfologicamente sconosciuto: non bloccare con FAIL articolo;
            # lascia al parser lessicale (OUT_OF_DOMAIN) la decisione
            continue
        ok = False
        for t in targets:
            g, n = t.get("GENDER"), t.get("NUMBER")
            if g in (None, "UNKNOWN") or n in (None, "UNKNOWN"):
                continue
            if det_compatible(w, nxt, g, n):
                ok = True
                break
        if not ok:
            issues.append({"type": "DET_ALLOMORPHY", "det": w, "next": nxt, "onset": onset_class(nxt)})
    return issues
