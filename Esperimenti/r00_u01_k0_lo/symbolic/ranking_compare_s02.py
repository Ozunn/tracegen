"""Confronto ranking su pool reale — GATE 1 (non certificazione editoriale)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from symbolic.candidate_search import query_role_candidates
from symbolic.freq_rank import DOC, compare_strategies
from symbolic.morph_lock import connect

OUT = Path(__file__).resolve().parent / "out"


def main() -> dict:
    con = connect()
    try:
        # pool square (V) — stesso pool, strategie diverse
        q = query_role_candidates(
            "square", mode="autonomous", max_keep=40, strategy="paradigm_breadth"
        )
        pool = list(q.get("candidates") or [])
        # arricchisci se manca lemma_forms_n
        from symbolic.freq_rank import enrich_candidate

        pool = [enrich_candidate(c, con) for c in pool]
        cmp = compare_strategies(pool, top_n=15)
        # campioni: overlap, only_b, weak
        report = {
            "role": "square",
            "pool_n": len(pool),
            "comparison": cmp,
            "positive_samples": (cmp.get("top_b") or [])[:5],
            "negative_or_weak": cmp.get("weak_sample") or [],
            "only_paradigm_not_alpha": cmp.get("only_b") or [],
            "doc": DOC,
            "external_sources_studied": {
                "wordfreq": {
                    "code_license": "Apache-2.0",
                    "data": "mixed CC BY-SA / attributions NOTICE.md",
                    "installed": False,
                    "decision": "STUDIED_NOT_INSTALLED — dipendenza + bundling dati",
                },
                "crepaldi_2015_subtlex_it": {
                    "url": "https://norare.clld.org/contributions/Crepaldi-2015-Frequency",
                    "license": "OSF Other / attribution required",
                    "decision": "STUDIED_NOT_ACQUIRED questo ciclo",
                },
                "parole_simple_clips": {
                    "license": "CC BY-SA 4.0 (CLARIN)",
                    "size_note": "~20MB non e' motivo di esclusione",
                    "decision": "STUDIED; acquisizione differita a mandato dedicato (schema+integrazione)",
                },
                "colfis": {"decision": "LICENSE_GAP — alternativa se licenza chiarita"},
                "tpas": {"decision": "LICENSE_UNKNOWN — escluso produzione"},
            },
            "limits": [
                "paradigm_breadth != frequenza corpus",
                "qualita editoriale assistita != certificazione umana",
                "scan a-z Morph-it: rappresentativo delle iniziali, non corpus parlato",
            ],
            "editorial_certified": False,
        }
    finally:
        con.close()
    OUT.mkdir(parents=True, exist_ok=True)
    dest = OUT / "S02_RANKING_COMPARE.json"
    dest.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"wrote": str(dest), "pool_n": report["pool_n"]}, ensure_ascii=False))
    return report


if __name__ == "__main__":
    main()
