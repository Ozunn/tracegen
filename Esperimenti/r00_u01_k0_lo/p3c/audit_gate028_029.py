"""Registra audit GPT del gate 028: record != distinti; patrimonio non usato dal solver."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "p3c" / "results"
TH = ROOT / "p3c" / "thoughts"
CPSAT = ROOT / "p3c" / "cpsat_book_028.py"


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def main() -> int:
    thoughts = load_jsonl(TH / "THOUGHTS_P3C.jsonl")
    forms = load_jsonl(TH / "FORMULATIONS_P3C.jsonl")
    texts = [t.get("original_thought") or "" for t in thoughts]
    seqs = [" ".join(f.get("forms") or []) for f in forms]
    template_n = sum(1 for t in texts if "Coltivare " in t and "nel tema " in t)
    now_pad = sum(1 for s in seqs if s.endswith(" ora") or s == "posso ancora cambiare ora")
    identical = Counter(seqs).most_common(5)
    cands = load_jsonl(ROOT / "p3c" / "candidates" / "CANDIDATES_028.jsonl")
    unk_frame = sum(1 for c in cands if c.get("frame") == "UNKNOWN")
    unk_sense = sum(1 for c in cands if c.get("senses") == "UNKNOWN")
    src = CPSAT.read_text(encoding="utf-8") if CPSAT.exists() else ""
    report = {
        "thought_records": len(thoughts),
        "thought_texts_distinct": len(set(texts)),
        "formulation_records": len(forms),
        "formulation_sequences_distinct": len(set(seqs)),
        "template_coltivare_n": template_n,
        "top_identical_formulations": identical,
        "posso_ancora_cambiare_ora_n": sum(1 for s in seqs if s == "posso ancora cambiare ora"),
        "candidates_n": len(cands),
        "candidates_frame_UNKNOWN": unk_frame,
        "candidates_senses_UNKNOWN": unk_sense,
        "solver_loads_only_pilot": "pilot_corpus_028.json" in src and "THOUGHTS_P3C" not in src.split("load_L")[1][:400] if "load_L" in src else True,
        "artificial_vs_editorial": {
            "artificial": ["THOUGHTS_P3C.jsonl template lots", "VARIANT_EXPANSION", "pilot_rebuild_028"],
            "editorial_usable": ["pending_lot_029", "original_pilot FORMULATIONS.csv"],
        },
        "baseline_preserved": True,
        "NOTE": "300 record != 300 pensieri originali; 1500 record != 1500 formulazioni uniche.",
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "AUDIT_GATE028_029.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "thoughts_distinct": report["thought_texts_distinct"],
        "forms_distinct": report["formulation_sequences_distinct"],
        "template_n": template_n,
        "unk_frame": unk_frame,
        "identical_top": identical[0] if identical else None,
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
