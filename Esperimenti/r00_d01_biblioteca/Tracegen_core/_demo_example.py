"""Esempio dimostrativo ingestione (non runner)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from Tracegen_core.morph import analyze_tokens
from Tracegen_core.normalize import normalize_text
from Tracegen_core.tokenize import segment_sentences, tokenize

text = "Ascoltarci nell'acqua del presente e gia una forma di cura."
text = "Ascoltarci nell'acqua del presente è già una forma di cura."
n = normalize_text(text)
toks = tokenize(n["normalized_text"])
morph = analyze_tokens(toks)
out = {
    "INPUT": text,
    "NORMALIZZATO": n["normalized_text"],
    "UNITA": segment_sentences(n["normalized_text"]),
    "TOKEN": [
        {
            "surface": t["surface"],
            "status": t["status"],
            "interpretazioni": [
                {"lemma": a.get("lemma"), "pos": a.get("pos"), "raw": a.get("raw")}
                for a in (t.get("analyses") or [])[:4]
            ],
        }
        for t in morph
        if not t.get("is_punct")
    ],
}
print(json.dumps(out, ensure_ascii=False, indent=2))
