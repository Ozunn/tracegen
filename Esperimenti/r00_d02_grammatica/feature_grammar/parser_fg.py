"""NLTK FeatureEarleyChartParser — Level A italiano."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VENDOR = ROOT / "vendor" / "nltk_pkg"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(VENDOR))

from nltk import FeatureEarleyChartParser
from nltk.grammar import FeatureGrammar

from feature_grammar.build_lexicon import RULES_CORE, lexicon_lines_for_token
from features.from_morph import readings_from_token


def build_grammar(tokens: list[dict]):
    lex_lines: list[str] = []
    missing: list[str] = []
    readings_map = {}
    for tok in tokens:
        w = tok["surface"].casefold()
        readings = readings_from_token(tok)
        readings_map[w] = readings
        lines = lexicon_lines_for_token(w, readings)
        if not lines:
            missing.append(w)
        lex_lines.extend(lines)
    uniq, seen = [], set()
    for ln in lex_lines:
        if ln not in seen:
            uniq.append(ln)
            seen.add(ln)
    meta = {"missing_lex": missing, "n_lex_lines": len(uniq), "readings": {
        k: [{"CATEGORY": r.get("CATEGORY"), "LEMMA": r.get("LEMMA"),
             "NUMBER": r.get("NUMBER"), "PERSON": r.get("PERSON"),
             "GENDER": r.get("GENDER"), "VERB_FORM": r.get("VERB_FORM")}
            for r in v] for k, v in readings_map.items()
    }}
    if missing:
        return None, meta
    text = RULES_CORE + "\n" + "\n".join(uniq) + "\n"
    try:
        gram = FeatureGrammar.fromstring(text)
    except Exception as e:
        meta["grammar_error"] = str(e)
        return None, meta
    meta["grammar_text"] = text
    return gram, meta


def parse_tokens(tokens: list[dict], timeout_trees: int = 20) -> dict:
    words = [t["surface"].casefold() for t in tokens]
    gram, meta = build_grammar(tokens)
    if gram is None:
        return {
            "ok": False,
            "status_hint": "OUT_OF_DOMAIN",
            "trees": [],
            "meta": meta,
            "words": words,
        }
    parser = FeatureEarleyChartParser(gram)
    trees = []
    try:
        for i, tree in enumerate(parser.parse(words)):
            trees.append(str(tree))
            if i + 1 >= timeout_trees:
                break
    except Exception as e:
        return {
            "ok": False,
            "status_hint": "UNKNOWN",
            "trees": [],
            "meta": {**meta, "parse_error": str(e)},
            "words": words,
        }
    return {
        "ok": bool(trees),
        "status_hint": "PASS" if trees else "FAIL",
        "trees": trees,
        "n_trees": len(trees),
        "meta": meta,
        "words": words,
        "engine": "nltk.FeatureEarleyChartParser",
        "independence": "FG+Morph-it+VALENCY table; non derivata dal PGF GF",
    }
