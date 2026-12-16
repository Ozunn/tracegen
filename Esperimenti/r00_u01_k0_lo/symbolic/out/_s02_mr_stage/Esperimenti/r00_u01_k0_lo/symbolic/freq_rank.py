"""
Ranking candidati — strategie confrontabili (non chiamare lemma_forms "frequenza corpus").

Strategie:
- alpha_poly: polisemia + lunghezza + alfa
- paradigm_breadth: ampiezza paradigma Morph-it (NON frequenza corpus)
- editorial_filter: penalizza forme rare/marginali (euristica)

Scan: tutte le lettere a-z (non subset a,c,e...).
wordfreq: Apache/CC BY-SA, studiato; non installato (dipendenza opzionale assente).
CoLFIS: LICENSE_GAP. PAROLE-SIMPLE-CLIPS: CC BY-SA, non acquisito in questo ciclo.
"""
from __future__ import annotations

from typing import Any, Literal

Strategy = Literal["alpha_poly", "paradigm_breadth", "editorial_filter"]

DOC = {
    "alpha_poly": "unusual,polysemy,len,alpha",
    "paradigm_breadth": "lemma_forms_n Morph-it (NON frequenza corpus)",
    "editorial_filter": "penalita' forme corte/polisemiche/tag nominali su ruoli verbali",
    "wordfreq": "STUDIED Apache-2.0 + data CC BY-SA; non installato in runtime",
    "colfis": "LICENSE_GAP",
    "parole_simple_clips": "CC BY-SA 4.0 STUDIED; non acquisito (beneficio vs costo)",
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
    # ampiezza paradigma — NON frequenza corpus
    out["paradigm_score"] = forms_n * 10 - poly * 3 - length_sweet(out.get("form") or "")
    out["familiarity_score"] = out["paradigm_score"]  # alias retrocompatibile
    tag = (out.get("pertinent_tag") or out.get("tag") or "")
    marginal = 0
    if poly >= 4:
        marginal += 2
    if len(out.get("form") or "") <= 4:
        marginal += 1
    if tag.startswith("NOUN") and (out.get("role_spec") or {}).get("pos") == "VER":
        marginal += 5
    out["editorial_penalty"] = marginal
    return out


def rank_key_alpha_poly(c: dict[str, Any]) -> tuple:
    return (
        1 if c.get("unusual") else 0,
        int(c.get("readings_n") or 99),
        len(c.get("form") or ""),
        (c.get("form") or "").lower(),
    )


def rank_key_paradigm(c: dict[str, Any]) -> tuple:
    return (
        1 if c.get("unusual") else 0,
        -int(c.get("paradigm_score") or 0),
        int(c.get("readings_n") or 99),
        length_sweet(c.get("form") or ""),
        (c.get("form") or "").lower(),
    )


def rank_key_editorial(c: dict[str, Any]) -> tuple:
    return (
        1 if c.get("unusual") else 0,
        int(c.get("editorial_penalty") or 0),
        -int(c.get("paradigm_score") or 0),
        (c.get("form") or "").lower(),
    )


def sort_candidates(
    items: list[dict[str, Any]],
    *,
    strategy: Strategy | str = "paradigm_breadth",
) -> list[dict[str, Any]]:
    # alias REV.C
    if strategy == "familiarity_proxy":
        strategy = "paradigm_breadth"
    keys = {
        "alpha_poly": rank_key_alpha_poly,
        "paradigm_breadth": rank_key_paradigm,
        "editorial_filter": rank_key_editorial,
    }
    key = keys.get(str(strategy), rank_key_paradigm)
    return sorted(items, key=key)


def stratified_prefixes(n_buckets: int = 26) -> list[str]:
    """Tutte le lettere a-z (copertura completa delle iniziali)."""
    letters = "abcdefghijklmnopqrstuvwxyz"
    if n_buckets >= 26:
        return list(letters)
    step = max(1, len(letters) // n_buckets)
    return [letters[i] for i in range(0, len(letters), step)]


def compare_strategies(
    pool: list[dict[str, Any]],
    *,
    top_n: int = 20,
) -> dict[str, Any]:
    a = sort_candidates(pool, strategy="alpha_poly")[:top_n]
    b = sort_candidates(pool, strategy="paradigm_breadth")[:top_n]
    c = sort_candidates(pool, strategy="editorial_filter")[:top_n]
    fa, fb, fc = [x.get("form") for x in a], [x.get("form") for x in b], [x.get("form") for x in c]
    return {
        "strategy_a": "alpha_poly",
        "strategy_b": "paradigm_breadth",
        "strategy_c": "editorial_filter",
        "top_a": fa,
        "top_b": fb,
        "top_c": fc,
        "overlap_ab": len(set(fa) & set(fb)),
        "overlap_bc": len(set(fb) & set(fc)),
        "only_b": [x for x in fb if x not in fa],
        "weak_sample": fb[-3:] if len(fb) >= 3 else fb,
        "doc": DOC,
        "note": "paradigm_breadth != frequenza corpus; valutazione editoriale assistita != certificazione umana",
    }
