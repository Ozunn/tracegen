"""G1 rigoroso D02-B: analisi completa via Feature Grammar (+ prova ispezionabile).

Contratto:
PASS  = almeno un albero FG che copre TUTTA la sequenza con feature unificate.
FAIL  = lessico di dominio presente ma nessuna analisi coerente.
OUT_OF_DOMAIN / UNKNOWN = lessico/costruzione insufficienti, o lingua mista.
Nessuna blacklist/whitelist di frasi.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D01 = ROOT.parent / "r00_d01_biblioteca"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(D01))

from Tracegen_core.language_check import check_language
from Tracegen_core.morph import analyze_tokens
from Tracegen_core.tokenize import tokenize
from articulate.decompose import decompose_printed
from feature_grammar.parser_fg import parse_tokens
from features.from_morph import readings_from_token


def _word_tokens(text: str) -> list[dict]:
    toks = analyze_tokens(tokenize(text))
    return [t for t in toks if t.get("kind") == "WORD"]


def verify(text: str) -> dict:
    original = text
    # punteggiatura: rimossa per il parsing Level A, ma segnalata
    punct = re.findall(r"[.,;:!?…«»\"']", text)
    tokens = _word_tokens(text)
    surfaces = [t["surface"] for t in tokens]
    lang = check_language(text)
    if lang["status"] in {"NON_ITALIAN", "MIXED_LANGUAGE"}:
        return {
            "text": original,
            "status": "OUT_OF_DOMAIN",
            "reason": "language",
            "language_status": lang["status"],
            "surfaces": surfaces,
            "proof": None,
        }
    if not tokens:
        return {
            "text": original,
            "status": "UNKNOWN",
            "reason": "empty",
            "surfaces": [],
            "proof": None,
        }

    articulations = [decompose_printed(t["surface"]) for t in tokens]
    readings = {t["surface"]: readings_from_token(t) for t in tokens}
    fg = parse_tokens(tokens)

    status = "UNKNOWN"
    reason = fg.get("status_hint")
    if reason == "OUT_OF_DOMAIN":
        status = "OUT_OF_DOMAIN"
    elif reason == "PASS" and fg.get("ok"):
        status = "PASS"
    elif reason == "FAIL":
        status = "FAIL"
    else:
        status = "UNKNOWN"

    proof = None
    if status == "PASS":
        proof = {
            "surfaces": surfaces,
            "n_tokens": len(surfaces),
            "coverage": "FULL_SEQUENCE",
            "trees": fg.get("trees", [])[:5],
            "n_analyses": fg.get("n_trees"),
            "engine": fg.get("engine"),
            "rules": [
                "S -> NP[NUM,PER] VP[NUM,PER]",
                "VP -> V[VAL=1] | V[VAL=2] NP",
                "NP -> Det N | Det A N | Det N A | A N | N",
            ],
            "constraints_satisfied": [
                "det_noun_gender_number_unify",
                "subject_verb_number_person_unify",
                "valency_in_domain",
                "no_unconsumed_tokens",
            ],
            "alternative_readings": readings,
            "punct_observed": punct,
            "grammar_version": "TracegenFG_LevelA_v1",
            "lexicon_version": "morph_it_048+DET_TABLE+VALENCY",
        }

    return {
        "text": original,
        "status": status,
        "reason": reason,
        "language_status": lang["status"],
        "surfaces": surfaces,
        "unanalyzed_words": fg.get("meta", {}).get("missing_lex", []),
        "articulations": articulations,
        "fg": {
            "ok": fg.get("ok"),
            "n_trees": fg.get("n_trees"),
            "trees_head": (fg.get("trees") or [None])[0],
            "independence": fg.get("independence"),
        },
        "proof": proof,
        "contract_note": (
            "PASS solo con albero FG completo; "
            "FAIL = dominio lessicale coperto ma unificazione/struttura impossibile; "
            "nessuna regex su frasi del benchmark."
        ),
    }
