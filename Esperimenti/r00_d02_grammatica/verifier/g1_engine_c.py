"""G1 D02-C: copertura input + articoli + FG estesa + prova ispezionabile."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from articles.allomorphy import check_det_sequence
from feature_grammar.parser_fg_c import parse_tokens
from features.from_morph import readings_from_token
from inputcov.coverage import analyze_coverage
from portable.language_check import check_language
from portable.morph_bridge import analyze_tokens
from portable.tokenize import tokenize


def verify(text: str, profile: str = "LITERARY_DEFAULT") -> dict:
    raw = text
    tokens = analyze_tokens(tokenize(raw))
    cov = analyze_coverage(tokens, raw, profile=profile)
    words = [t for t in tokens if t.get("kind") == "WORD"]
    surfaces = [t["surface"] for t in words]

    lang = check_language(raw)
    if lang["status"] in {"NON_ITALIAN", "MIXED_LANGUAGE"}:
        return _out(raw, "OUT_OF_DOMAIN", "language", surfaces, cov, None, lang)

    if not cov.ok:
        return _out(raw, "REJECTED_IN_DOMAIN", cov.reason, surfaces, cov, None, lang)

    if not words:
        return _out(raw, "UNKNOWN", "empty", surfaces, cov, None, lang)

    feats = {t["surface"].casefold(): readings_from_token(t) for t in words}
    art_issues = check_det_sequence(surfaces, feats)
    if art_issues:
        return _out(
            raw,
            "REJECTED_IN_DOMAIN",
            "article_allomorphy",
            surfaces,
            cov,
            {"article_issues": art_issues},
            lang,
        )

    fg = parse_tokens(words)
    if fg.get("status_hint") == "TIMEOUT" and not fg.get("ok"):
        status = "TIMEOUT"
    elif fg.get("status_hint") == "OUT_OF_DOMAIN":
        status = "OUT_OF_DOMAIN"
    elif fg.get("ok"):
        status = "VERIFIED_IN_DOMAIN"
    elif fg.get("status_hint") == "FAIL":
        status = "REJECTED_IN_DOMAIN"
    else:
        status = "UNKNOWN"

    proof = None
    if status == "VERIFIED_IN_DOMAIN":
        proof = {
            "coverage": "FULL_INPUT",
            "consumed_tokens": surfaces,
            "authorized_normalization": cov.authorized_normalization,
            "trees": fg.get("trees", [])[:5],
            "n_trees_collected": fg.get("n_trees"),
            "enumeration": fg.get("enumeration"),
            "elapsed_s": fg.get("elapsed_s"),
            "article_check": "PASS",
            "engine": fg.get("engine"),
            "grammar_version": "TracegenCNL_D02C_v1",
            "note": fg.get("note"),
        }
    return _out(raw, status, fg.get("status_hint"), surfaces, cov, {"fg": fg, "proof": proof}, lang)


def _out(raw, status, reason, surfaces, cov, extra, lang):
    base = {
        "text": raw,
        "status": status,
        "reason": reason,
        "language_status": lang.get("status"),
        "surfaces": surfaces,
        "input_coverage": {
            "ok": cov.ok,
            "profile": cov.profile,
            "unrecognized": cov.unrecognized,
            "authorized_normalization": cov.authorized_normalization,
        },
        "contract_note": (
            "PASS=VERIFIED_IN_DOMAIN richiede copertura input + allomorfia articoli + albero FG; "
            "nessuna blacklist di frasi."
        ),
    }
    if extra:
        base.update(extra)
    # compat alias
    if status == "VERIFIED_IN_DOMAIN":
        base["legacy_status"] = "PASS"
    elif status == "REJECTED_IN_DOMAIN":
        base["legacy_status"] = "FAIL"
    else:
        base["legacy_status"] = status
    return base
