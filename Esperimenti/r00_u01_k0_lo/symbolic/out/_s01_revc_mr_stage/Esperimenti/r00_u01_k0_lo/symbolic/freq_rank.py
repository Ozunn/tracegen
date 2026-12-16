"""
Ranking candidati S01 — due strategie confrontabili sullo stesso pool.

Strategia ALPHA_POLY (REV.B): unusual, polisemia, lunghezza, alfa.
Strategia FAMILIARITY_PROXY (REV.C): familiarita' euristica da Morph-it
  (conteggio forme del lemma + bassa polisemia + lunghezza 5-10)
  + campionamento stratificato per prefisso (riduce bias alfabetico).

CoLFIS: accesso gratuito ma licenza formale assente (LICENSE_GAP).
Non acquisito come fondamento produttivo in questo mandato.
"""
from __future__ import annotations

from typing import Any, Literal

Strategy = Literal["alpha_poly", "familiarity_proxy"]

DOC = {
    "alpha_poly": "unusual,polysemy,len,alpha — bias alfabetico se scan LIMIT",
    "familiarity_proxy": (
        "lemma_forms_n (proxy), inverse_polysemy, length_sweetspot, alpha; "
        "scan stratificato A-Z"
    ),
    "colfis": "STUDIED; download gratuito; no formal license -> non produttivo",
}


def length_sweet(form: str) -> int:
    n = len(form or "")
    if 5 <= n <= 10:
        return 0
    if 4 <= n <= 12:
        return 1
    return 2


def lemma_form_count(con, lemma: str) -> int:
    if not lemma:
        return 0
    row = con.execute(
        "SELECT COUNT(DISTINCT form) FROM morph WHERE lemma = ?", (lemma,)
    ).fetchone()
    return int(row[0] or 0) if row else 0


def enrich_candidate(c: dict[str, Any], con) -> dict[str, Any]:
    out = dict(c)
    lemma = out.get("lemma") or ""
    if "lemma_forms_n" not in out:
        out["lemma_forms_n"] = lemma_form_count(con, lemma)
    poly = int(out.get("readings_n") or 99)
    forms_n = int(out.get("lemma_forms_n") or 0)
    # familiarita': piu' forme del lemma -> tipicamente paradigma piu' comune
    out["familiarity_score"] = forms_n * 10 - poly * 3 - length_sweet(out.get("form") or "")
    return out


def rank_key_alpha_poly(c: dict[str, Any]) -> tuple:
    return (
        1 if c.get("unusual") else 0,
        int(c.get("readings_n") or 99),
        len(c.get("form") or ""),
        len(c.get("lemma") or ""),
        (c.get("form") or "").lower(),
    )


def rank_key_familiarity(c: dict[str, Any]) -> tuple:
    # maggiore familiarity_score prima -> invertire con negazione
    return (
        1 if c.get("unusual") else 0,
        -int(c.get("familiarity_score") or 0),
        int(c.get("readings_n") or 99),
        length_sweet(c.get("form") or ""),
        (c.get("form") or "").lower(),
    )


def sort_candidates(
    items: list[dict[str, Any]],
    *,
    strategy: Strategy = "familiarity_proxy",
) -> list[dict[str, Any]]:
    key = rank_key_familiarity if strategy == "familiarity_proxy" else rank_key_alpha_poly
    return sorted(items, key=key)


def stratified_prefixes(n_buckets: int = 13) -> list[str]:
    """Prefissi A-Z raggruppati per ridurre bias sulle sole 'a…'."""
    letters = "abcdefghijklmnopqrstuvwxyz"
    step = max(1, len(letters) // n_buckets)
    out = []
    for i in range(0, len(letters), step):
        out.append(letters[i])
    return out


def compare_strategies(
    pool: list[dict[str, Any]],
    *,
    top_n: int = 20,
) -> dict[str, Any]:
    a = sort_candidates(pool, strategy="alpha_poly")[:top_n]
    b = sort_candidates(pool, strategy="familiarity_proxy")[:top_n]
    fa = [c.get("form") for c in a]
    fb = [c.get("form") for c in b]
    return {
        "strategy_a": "alpha_poly",
        "strategy_b": "familiarity_proxy",
        "top_a": fa,
        "top_b": fb,
        "overlap_n": len(set(fa) & set(fb)),
        "only_a": [x for x in fa if x not in fb],
        "only_b": [x for x in fb if x not in fa],
        "doc": DOC,
    }
