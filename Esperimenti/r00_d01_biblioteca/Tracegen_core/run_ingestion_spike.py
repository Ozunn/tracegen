"""Ingestione biblioteca italiana reale (niente fixture nel corpus)."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from Tracegen_core.adapters import load_jsonl
from Tracegen_core.pipeline import ingest_many, write_jsonl, sha

OUT = Path(__file__).resolve().parent / "out"
LIB = ROOT / "Biblioteca" / "ITALIAN_LIBRARY" / "ITALIAN_LIBRARY.jsonl"
RES = ROOT / "results"


def slim(r: dict) -> dict:
    return {
        "record_id": r.get("record_id"),
        "text_it": r.get("normalized_text"),
        "original_text": r.get("original_text"),
        "normalized_hash": r.get("normalized_hash"),
        "language_check": r.get("language_check"),
        "source_id": r.get("source_id"),
        "source_locator": r.get("source_locator"),
        "provenance": r.get("provenance"),
        "rights_eval": r.get("rights_eval"),
        "editorial_status": r.get("editorial_status"),
        "gate": r.get("gate"),
        "documentary_valid": r.get("documentary_valid"),
        "linguistic_candidate": r.get("linguistic_candidate"),
        "productive_corpus": r.get("productive_corpus"),
        "morph_stats": r.get("morph_stats"),
        "sentences": r.get("sentences"),
        "token_preview": [
            {
                "surface": t.get("surface"),
                "status": t.get("status"),
                "kind": t.get("kind"),
                "components": [
                    {"component": c.get("component"), "status": c.get("status")}
                    for c in (t.get("components") or [])
                ],
                "lemmas": sorted({a.get("lemma") for a in t.get("analyses", []) if a.get("lemma")}),
                "pos": sorted({a.get("pos") for a in t.get("analyses", []) if a.get("pos")}),
            }
            for t in r.get("tokens", [])
            if t.get("kind") == "WORD"
        ][:40],
        "schema_version": r.get("schema_version"),
    }


def canonical_blob(rows: list[dict]) -> str:
    return "\n".join(json.dumps(slim(r), ensure_ascii=False, sort_keys=True) for r in rows)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    RES.mkdir(exist_ok=True)
    if not LIB.exists():
        print(json.dumps({"ok": False, "error": "ITALIAN_LIBRARY_missing"}))
        return 2
    t0 = time.perf_counter()
    records = load_jsonl(LIB)
    a = ingest_many(records)
    b = ingest_many(records)
    ca, cb = canonical_blob(a), canonical_blob(b)
    match = ca == cb and sha(ca) == sha(cb)

    corpus = [slim(r) for r in a]
    write_jsonl(OUT / "ITALIAN_LIBRARY_INGESTED.jsonl", corpus)
    write_jsonl(RES / "ITALIAN_LIBRARY.jsonl", corpus)
    # audit senza token completi per peso: salva stats only path
    audit = [{k: v for k, v in r.items() if k != "tokens"} for r in a]
    write_jsonl(OUT / "INGESTION_AUDIT_SLIM.jsonl", audit)

    gates = {}
    for r in a:
        gates[r["gate"]] = gates.get(r["gate"], 0) + 1
    report = {
        "n_input": len(records),
        "n_output": len(a),
        "gates": gates,
        "dual_run_full_canonical_match": match,
        "canonical_sha256": sha(ca),
        "seconds": round(time.perf_counter() - t0, 3),
        "offline": True,
        "llm_runtime": False,
        "fixtures_in_corpus": False,
    }
    (OUT / "INGESTION_SPIKE_REPORT.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (RES / "INGESTION_SPIKE_REPORT.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    return 0 if match else 3


if __name__ == "__main__":
    raise SystemExit(main())
