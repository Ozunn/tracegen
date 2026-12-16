"""Analisi token usando portable.morph_it (fixture o full)."""
from __future__ import annotations

from portable.morph_it import analyze, load_index

_INDEX = None


def get_index():
    global _INDEX
    if _INDEX is None:
        _INDEX = load_index()
    return _INDEX


def analyze_tokens(tokens: list[dict]) -> list[dict]:
    idx = get_index()
    out = []
    for tok in tokens:
        kind = tok.get("kind")
        if tok.get("is_punct") or kind in {"WHITESPACE", "PUNCT"}:
            st = "PUNCT" if tok.get("is_punct") or kind == "PUNCT" else "SKIP"
            out.append({**tok, "analyses": [], "components": [], "status": st})
            continue
        if kind in {"CJK", "CYRILLIC", "UNRECOGNIZED"}:
            out.append({**tok, "analyses": [], "components": [], "status": "NON_ITALIAN_SCRIPT"})
            continue
        an = analyze(tok["surface"], idx)
        if an:
            status = "AMBIGUOUS" if len(an) > 1 else "KNOWN"
            out.append({**tok, "analyses": an, "components": [], "status": status})
            continue
        if "'" in tok["surface"]:
            left, right = tok["surface"].split("'", 1)
            comps = []
            for cand in (left + "'", left, right):
                if not cand:
                    continue
                hit = analyze(cand, idx)
                if hit:
                    comps.append({"component": cand, "analyses": hit})
            if comps:
                out.append({**tok, "analyses": [], "components": comps, "status": "PARTIAL_COMPONENTS"})
                continue
        out.append({**tok, "analyses": [], "components": [], "status": "UNKNOWN"})
    return out
