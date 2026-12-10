"""Accettori G1/G2/G3 indipendenti. Accordo solo soggetto-verbo, non oggetto."""
from __future__ import annotations

from typing import Dict, FrozenSet, Iterable, List, Optional, Sequence, Tuple


def has_functions(seq: Sequence[FrozenSet[str]], required: Iterable[str]) -> bool:
    bag = set()
    for fs in seq:
        bag |= set(fs)
    return set(required) <= bag


def abstract_svtm_closed(order_roles: Sequence[str], k: int) -> bool:
    """Modello Addendum: chiusura se S e V presenti nel prefisso k, k>=3,
    e almeno uno tra T e M nel prefisso."""
    if k < 3:
        return False
    pref = set(order_roles[:k])
    return bool({"S", "V"} <= pref and ({"T", "M"} & pref))


def g1_feature_parse(functions: Sequence[FrozenSet[str]]) -> Dict[str, object]:
    """Parser a feature minimale: cerca un'analisi S-V-(O|ADV)* senza accordo oggetto."""
    n = len(functions)
    if n < 3:
        return {"ok": False, "why": "too_short", "analyses": []}
    analyses = []
    # Prova assegnare un soggetto e un verbo compatibili in posizioni i<j
    for i in range(n):
        if "S" not in functions[i] and "N" not in functions[i]:
            continue
        for j in range(i + 1, n):
            if "V" not in functions[j]:
                continue
            analyses.append({"subj": i, "verb": j})
    if not analyses:
        return {"ok": False, "why": "no_SV_span", "analyses": []}
    return {"ok": True, "why": "ok", "analyses": analyses}


def g1_number_subj_verb(tokens: Sequence[dict]) -> Tuple[bool, str]:
    """Accordo numerico SOLO soggetto-verbo. L'oggetto non e vincolato."""
    # tokens: surface, num, role in {S,V,O,OTHER}
    subj = next((t for t in tokens if t.get("role") == "S"), None)
    verb = next((t for t in tokens if t.get("role") == "V"), None)
    if not subj or not verb:
        return False, "missing_SV"
    if subj.get("num") and verb.get("num") and subj["num"] != verb["num"]:
        return False, "subj_verb_number"
    return True, "ok"


def g2_frame_ok(senses: Sequence[FrozenSet[str]],
                frames: Sequence[Tuple[str, ...]]) -> Tuple[bool, str]:
    """Compatibilita tipata: almeno un frame ammesso coperto. Non implica coerenza profonda."""
    flat = [next(iter(s)) if s else "" for s in senses]
    for fr in frames:
        if len(flat) >= len(fr) and tuple(flat[: len(fr)]) == fr:
            return True, "ok"
    # soft: presence of required sense types
    bag = set(flat)
    if "danger_advice" in bag:
        return False, "unsafe_sense"
    return True, "typed_ok_not_deep"


def g3_editorial(words: Sequence[str], banned: Sequence[str],
                 min_len: int = 3) -> Tuple[bool, str]:
    if len(words) < min_len:
        return False, "too_short_for_trace"
    text = " ".join(words).lower()
    for b in banned:
        if b in text:
            return False, f"banned:{b}"
    # banality heuristic: extreme repetition
    if len(set(words)) == 1:
        return False, "tautology_repeat"
    return True, "ok"


def classify(words: Sequence[str], functions: Sequence[FrozenSet[str]],
             senses: Optional[Sequence[FrozenSet[str]]] = None,
             frames: Optional[Sequence[Tuple[str, ...]]] = None,
             banned: Optional[Sequence[str]] = None) -> Dict[str, str]:
    out = {
        "G0": "PASS" if len(words) >= 1 else "FAIL",
        "G1": "NOT_TESTED",
        "G2": "NOT_TESTED",
        "G3": "NOT_TESTED",
    }
    # G0 chiusura editoriale minima: non e G0 percorso; trace closure >=3
    g1 = g1_feature_parse(functions)
    out["G1"] = "PASS" if g1["ok"] else f"FAIL:{g1['why']}"
    if senses is not None and frames is not None and g1["ok"]:
        ok2, why2 = g2_frame_ok(senses, frames)
        out["G2"] = "PASS" if ok2 else f"FAIL:{why2}"
    else:
        out["G2"] = "UNKNOWN" if senses is None else out["G2"]
    ok3, why3 = g3_editorial(words, banned or [], min_len=3)
    out["G3"] = "PASS" if ok3 else f"FAIL:{why3}"
    return out
