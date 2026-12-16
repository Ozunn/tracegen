"""FeatureEarleyChartParser D02-C con limiti di risorse."""
from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "vendor" / "nltk_pkg"))

from nltk import FeatureEarleyChartParser
from nltk.grammar import FeatureGrammar

from feature_grammar.build_lexicon_c import RULES_CORE, lexicon_lines_for_token
from features.from_morph import readings_from_token


def build_grammar(tokens: list[dict]):
    lex_lines, missing = [], []
    for tok in tokens:
        w = tok["surface"].casefold()
        readings = readings_from_token(tok)
        lines = lexicon_lines_for_token(w, readings)
        if not lines:
            missing.append(w)
        lex_lines.extend(lines)
    uniq, seen = [], set()
    for ln in lex_lines:
        if ln not in seen:
            uniq.append(ln)
            seen.add(ln)
    meta = {"missing_lex": missing, "n_lex_lines": len(uniq)}
    if missing:
        return None, meta
    text = RULES_CORE + "\n" + "\n".join(uniq) + "\n"
    try:
        return FeatureGrammar.fromstring(text), meta
    except Exception as e:
        meta["grammar_error"] = str(e)
        return None, meta


def parse_tokens(
    tokens: list[dict],
    max_trees: int = 50,
    time_limit_s: float = 2.0,
) -> dict:
    words = [t["surface"].casefold() for t in tokens]
    gram, meta = build_grammar(tokens)
    if gram is None:
        return {
            "ok": False,
            "status_hint": "OUT_OF_DOMAIN",
            "trees": [],
            "enumeration": "NONE",
            "meta": meta,
            "words": words,
        }
    parser = FeatureEarleyChartParser(gram)
    trees, t0 = [], time.perf_counter()
    truncated = False
    timed_out = False
    try:
        for i, tree in enumerate(parser.parse(words)):
            if time.perf_counter() - t0 > time_limit_s:
                timed_out = True
                break
            trees.append(str(tree))
            if i + 1 >= max_trees:
                truncated = True
                break
    except Exception as e:
        return {
            "ok": False,
            "status_hint": "UNKNOWN",
            "trees": [],
            "enumeration": "ANALYSIS_ERROR",
            "meta": {**meta, "parse_error": str(e)},
            "words": words,
            "elapsed_s": round(time.perf_counter() - t0, 4),
        }
    elapsed = round(time.perf_counter() - t0, 4)
    if timed_out and not trees:
        enum, hint = "TIMEOUT", "TIMEOUT"
    elif timed_out:
        enum, hint = "TIMEOUT", ("PASS" if trees else "TIMEOUT")
    elif truncated:
        enum, hint = "TRUNCATED_ENUMERATION", ("PASS" if trees else "FAIL")
    else:
        enum, hint = "COMPLETE_ENUMERATION", ("PASS" if trees else "FAIL")
    return {
        "ok": bool(trees),
        "status_hint": hint,
        "trees": trees,
        "n_trees": len(trees),
        "enumeration": enum,
        "elapsed_s": elapsed,
        "time_limit_s": time_limit_s,
        "max_trees": max_trees,
        "meta": meta,
        "words": words,
        "engine": "nltk.FeatureEarleyChartParser",
        "note": "n_trees limitati non implicano assenza di altre letture se TRUNCATED/TIMEOUT",
    }
