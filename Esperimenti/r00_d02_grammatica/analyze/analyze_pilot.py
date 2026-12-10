"""D02-D: analisi morfosintattica del corpus letterario pilota."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D01 = ROOT.parent / "r00_d01_biblioteca"
sys.path.insert(0, str(D01))

from Tracegen_core.morph import analyze_tokens
from Tracegen_core.tokenize import tokenize


def analyze_unit(rec: dict) -> dict:
    text = rec.get("text_it") or ""
    tokens = analyze_tokens(tokenize(text))
    words = [t for t in tokens if t.get("kind") == "WORD"]
    known = sum(1 for t in words if t.get("status") == "KNOWN")
    amb = sum(1 for t in words if t.get("status") == "AMBIGUOUS")
    unk = sum(1 for t in words if t.get("status") == "UNKNOWN")
    partial = sum(1 for t in words if t.get("status") == "PARTIAL_COMPONENTS")
    amb_forms = [t["surface"] for t in words if t.get("status") == "AMBIGUOUS"]
    return {
        "record_id": rec.get("record_id"),
        "source_id": rec.get("source_id"),
        "n_words": len(words),
        "known": known,
        "ambiguous": amb,
        "unknown": unk,
        "partial": partial,
        "coverage": (known + amb) / len(words) if words else 0.0,
        "ambiguous_forms": amb_forms[:12],
        "structure_status": "OBSERVED_SURFACE" if words else "EMPTY",
        "reusable_structure": "HYPOTHETICAL",
        "verified_structure": "UNKNOWN",
        "limits": "Niente albero inventato se GF non riconosce la frase intera",
    }


def main() -> int:
    pilot = ROOT / "corpus" / "PILOT_LITERARY.jsonl"
    rows = []
    if pilot.exists():
        for line in pilot.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rows.append(analyze_unit(json.loads(line)))
    cov = [r["coverage"] for r in rows]
    summary = {
        "n_units": len(rows),
        "mean_coverage": sum(cov) / len(cov) if cov else 0.0,
        "units_cov_ge_0_7": sum(1 for c in cov if c >= 0.7),
        "units_cov_ge_0_9": sum(1 for c in cov if c >= 0.9),
        "note": "Copertura morfologica Morph-it!; non equivale a parsing sintattico completo",
    }
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    with (out / "PILOT_MORPH_ANALYSIS.jsonl").open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    (out / "PILOT_MORPH_SUMMARY.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
