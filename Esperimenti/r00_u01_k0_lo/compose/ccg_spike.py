"""Spike CCG NLTK + confronto Feature/pattern (LO-01/04)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# try vendor from D02 lab
NLTK_PATHS = [
    ROOT.parent / "r00_d02_grammatica" / "vendor" / "nltk_pkg",
]


def try_ccg() -> dict:
    for p in NLTK_PATHS:
        if p.exists():
            sys.path.insert(0, str(p))
    try:
        from nltk.ccg import chart, lexicon
    except Exception as e:
        return {
            "available": False,
            "error": str(e),
            "note": "REVIEW_FIXTURE: CCG opzionale; R_FLEX resta autoritativo per K0",
        }

    lex_str = """
:- S, NP, N, A
la => NP/N
memoria => N
ricordi => NP
custodisce => (S\\NP)/NP
il => NP/N
cielo => N
dura => S\\NP
tutto => NP
cambia => S\\NP
oggi => S\\S
"""
    lex = lexicon.fromstring(lex_str)
    parser = chart.CCGChartParser(lex, chart.ApplicationRuleSet)
    cases = [
        "la memoria custodisce ricordi",
        "memoria la custodisce ricordi",
        "la memoria ricordi custodisce",
        "il cielo dura",
        "tutto cambia oggi",
        "oggi cambia tutto",
        "cambia tutto oggi",
        "oggi tutto cambia",
        "tutto oggi cambia",
        "cambia oggi tutto",
    ]
    rows = []
    for text in cases:
        trees = list(parser.parse(text.split()))
        rows.append({"text": text, "n_trees": len(trees), "ok": len(trees) > 0})
    # pure ApplicationRuleSet may not parse Adv composition S\\S with S freely in all orders
    return {
        "available": True,
        "nltk": "imported",
        "rules": "ApplicationRuleSet",
        "rows": rows,
        "note": "CCG dimostra direzionalita sul lessico artificiale; non grammatica italiana completa; feature agreement non nativo",
    }


def pattern_engine_flex(forms: list[str]) -> dict:
    """Regola compositiva: un INDEF + un V1 + un ADV in qualsiasi ordine → S."""
    CAT = {"tutto": "INDEF", "cambia": "V1", "oggi": "ADV", "nasce": "V1", "dura": "V1"}
    if len(forms) != 3:
        return {"ok": False, "reason": "len"}
    cats = [CAT.get(f) for f in forms]
    if None in cats:
        return {"ok": False, "reason": "unknown"}
    if sorted(cats) == ["ADV", "INDEF", "V1"]:
        return {"ok": True, "kind": "FLEX_PERM", "cats": cats, "semantics": ["CHANGE", "EVERYTHING", "TODAY"]}
    return {"ok": False, "reason": "cat_multiset"}


def main() -> int:
    ccg = try_ccg()
    flex_rows = []
    import itertools
    base = ["tutto", "cambia", "oggi"]
    for perm in itertools.permutations(base):
        r = pattern_engine_flex(list(perm))
        flex_rows.append({"text": " ".join(perm), **r})
    out = {
        "ccg": ccg,
        "flex_rule": {
            "description": "closure iff multiset categories == {INDEF,V1,ADV}",
            "rows": flex_rows,
            "all_six": all(r["ok"] for r in flex_rows),
        },
        "comparison": {
            "CCG": "utile per direzionalita NP/N e (S\\NP)/NP; limitato su ADV flottante con solo ApplicationRuleSet",
            "FLEX_RULE": "derivata da tipi di categoria, non whitelist di stringhe; adatta a T5 N=3",
            "FeatureGrammar_U01": "robusta su SVO/accordi; FIRST(L) solo DET/NEG → incompatibile T1-P3",
            "decision": "modello oggetti indipendente; per K0 usare regola FLEX tipizzata; CCG spike conservato",
        },
    }
    (ROOT / "results" / "PARSER_COMPARISON.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"ccg_available": ccg.get("available"), "flex_all_six": out["flex_rule"]["all_six"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
