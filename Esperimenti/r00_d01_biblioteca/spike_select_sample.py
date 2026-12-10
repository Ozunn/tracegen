"""Seleziona campione 40 unita per spike traduzione D01-D."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "Biblioteca" / "SOURCE_LIBRARY" / "CORPUS_APPROVED.jsonl"
OUT = ROOT / "Biblioteca" / "ITALIAN_REFERENCE_LIBRARY" / "SPIKE_SAMPLE.jsonl"

# locator mirati per diversita qualitativa
PICKS = {
    "tagore_stray_birds_en": ["1", "8", "9", "43", "100", "217", "277", "326"],
    "gibran_prophet_en": ["On Love", "On Pain", "On Freedom", "On Self-Knowledge", "On Joy and Sorrow"],
    "tao_legge_en": ["1", "8", "11", "22", "33", "48", "76"],
    "buddhism_dhp_en_sujato": ["dhp1", "dhp5", "dhp50", "dhp100", "dhp183", "dhp277", "dhp372"],
    "zen_faith_in_mind": None,  # tutto (1 unita)
}


def main() -> None:
    rows = [json.loads(l) for l in SRC.read_text(encoding="utf-8").splitlines() if l.strip()]
    by = {}
    for r in rows:
        by.setdefault(r["collection_id"], []).append(r)
    sample = []
    for cid, locs in PICKS.items():
        items = by.get(cid, [])
        if not items:
            continue
        if locs is None:
            sample.extend(items)
            continue
        wanted = set(locs)
        for r in items:
            if str(r["source_locator"]) in wanted:
                sample.append(r)
    # aggiungi 2 zen gateless brevi candidati se presenti
    zen = [r for r in by.get("zen_gateless_barrier", []) if r.get("unit_role") != "preface_or_comment"]
    sample.extend(zen[2:5])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8") as f:
        for r in sample:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(json.dumps({"n": len(sample), "collections": sorted({r['collection_id'] for r in sample})}, indent=2))


if __name__ == "__main__":
    main()
