"""Copertura integrale dell'input — nessuna parte ignorata senza regola."""
from __future__ import annotations

from dataclasses import dataclass


PROFILES = {
    "LITERARY_DEFAULT": {
        "allow_final_punct": True,
        "allow_internal_punct": False,
        "allow_symbols": False,
    },
    "TRACCIA_SENZA_PUNTEGGIATURA": {
        "allow_final_punct": False,
        "allow_internal_punct": False,
        "allow_symbols": False,
    },
    "TESTO_LETTERARIO": {
        "allow_final_punct": True,
        "allow_internal_punct": True,  # richiede segmentazione esplicita
        "allow_symbols": False,
    },
}


@dataclass
class CoverageReport:
    profile: str
    raw_input: str
    tokens: list
    syntactic_tokens: list
    authorized_normalization: list
    unrecognized: list
    ok: bool
    status: str
    reason: str


def analyze_coverage(tokens: list[dict], raw: str, profile: str = "LITERARY_DEFAULT") -> CoverageReport:
    cfg = PROFILES.get(profile, PROFILES["LITERARY_DEFAULT"])
    unrecognized = []
    authorized = []
    syntactic = []
    non_ws = [t for t in tokens if t.get("kind") != "WHITESPACE"]
    # verifica copertura caratteri
    covered = set()
    for t in tokens:
        for i in range(t["start"], t["end"]):
            covered.add(i)
    gaps = [i for i in range(len(raw)) if i not in covered and not raw[i].isspace()]
    if gaps:
        unrecognized.append({"type": "CHAR_GAP", "indexes": gaps[:20]})

    puncts = [t for t in non_ws if t.get("kind") == "PUNCT"]
    words = [t for t in non_ws if t.get("kind") == "WORD"]
    others = [t for t in non_ws if t.get("kind") not in {"WORD", "PUNCT"}]

    for t in others:
        unrecognized.append({"type": "FOREIGN_OR_SYMBOL", "surface": t["surface"], "kind": t["kind"]})

    # simboli ASCII non letterari
    for t in words:
        if any(ch in t["surface"] for ch in "@#$%^&*{}[]\\|<>"):
            unrecognized.append({"type": "SYMBOL_IN_WORD", "surface": t["surface"]})

    if puncts:
        last_word_end = words[-1]["end"] if words else -1
        for t in puncts:
            is_final = t["start"] >= last_word_end and t["surface"] in ".!?…:"
            if is_final and cfg["allow_final_punct"]:
                authorized.append({"rule": "FINAL_SENTENCE_PUNCT", "surface": t["surface"]})
            elif cfg["allow_internal_punct"] and t["surface"] in ",;:—-«»\"":
                authorized.append({"rule": "INTERNAL_CLAUSE_PUNCT", "surface": t["surface"]})
            elif cfg["allow_internal_punct"] and t["surface"] in ".!?":
                # multi-sentence: non e' una singola proposizione nel profilo clausola
                unrecognized.append({"type": "SENTENCE_BOUNDARY_IN_UNIT", "surface": t["surface"]})
            else:
                unrecognized.append({"type": "UNAUTHORIZED_PUNCT", "surface": t["surface"]})

    syntactic = words
    if unrecognized:
        return CoverageReport(
            profile=profile,
            raw_input=raw,
            tokens=tokens,
            syntactic_tokens=syntactic,
            authorized_normalization=authorized,
            unrecognized=unrecognized,
            ok=False,
            status="REJECTED_IN_DOMAIN",
            reason="input_not_fully_consumable",
        )
    return CoverageReport(
        profile=profile,
        raw_input=raw,
        tokens=tokens,
        syntactic_tokens=syntactic,
        authorized_normalization=authorized,
        unrecognized=[],
        ok=True,
        status="COVERED",
        reason="full_coverage",
    )
