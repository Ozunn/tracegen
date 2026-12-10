"""Analisi morfologica Morph-it!: distingue occorrenza, token, componenti."""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parents[1]
# vendor locale (Must review) + fallback lab r00_lingua
VENDOR = Path(__file__).resolve().parent / "vendor"
LINGUA = ROOT.parent / "r00_lingua"
for p in (str(VENDOR), str(LINGUA)):
    if p not in sys.path:
        sys.path.insert(0, p)

from morph_it import analyze, load_index  # noqa: E402

_INDEX: Dict[str, List[dict]] | None = None


def get_index():
    global _INDEX
    if _INDEX is None:
        _INDEX = load_index()
    return _INDEX


def _analyze_surface(surface: str, idx) -> tuple[list[dict], str, list[dict]]:
    """Ritorna (analyses, status, components)."""
    an = analyze(surface, idx)
    if an:
        status = "AMBIGUOUS" if len(an) > 1 else "KNOWN"
        return an, status, []
    if "'" in surface:
        left, right = surface.split("'", 1)
        comps = []
        for cand in (left + "'", left, right):
            if not cand:
                continue
            hit = analyze(cand, idx)
            if hit:
                comps.append(
                    {
                        "component": cand,
                        "analyses": hit,
                        "status": "AMBIGUOUS" if len(hit) > 1 else "KNOWN",
                    }
                )
        if comps:
            # NON elevare l'occorrenza intera a KNOWN se manca copertura completa
            return [], "PARTIAL_COMPONENTS", comps
    return [], "UNKNOWN", []


def analyze_tokens(tokens: list[dict]) -> list[dict]:
    idx = get_index()
    out = []
    for tok in tokens:
        kind = tok.get("kind")
        if tok.get("is_punct") or kind in {"WHITESPACE", "PUNCT"}:
            out.append({**tok, "analyses": [], "components": [], "status": "PUNCT" if tok.get("is_punct") or kind == "PUNCT" else "SKIP"})
            continue
        if kind in {"CJK", "CYRILLIC", "UNRECOGNIZED", "COVERAGE_ERROR"}:
            out.append({**tok, "analyses": [], "components": [], "status": "NON_ITALIAN_SCRIPT"})
            continue
        an, status, comps = _analyze_surface(tok["surface"], idx)
        out.append(
            {
                **tok,
                "printable_occurrence": tok["surface"],
                "analyses": an,
                "components": comps,
                "status": status,
            }
        )
    return out
