"""Pipeline D01-B: Leopardi livelli 1/2 + diritti fail-closed."""
from __future__ import annotations

import json
import sqlite3
import statistics
from datetime import datetime, timezone
from pathlib import Path

from adapters.wikisource_leopardi import extract_all
from core.dedupe import dedupe_records
from core.rights import filter_commercial

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "corpus"
RES = ROOT / "results"
REG = json.loads((ROOT / "sources" / "registry.json").read_text(encoding="utf-8"))


def write_jsonl(path: Path, rows: list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def median(xs):
    return statistics.median(xs) if xs else None


def main() -> None:
    RES.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    raw = extract_all()
    for r in raw:
        r["created_at"] = stamp
    kept, dups = dedupe_records(raw)
    verified = [r for r in kept if r["quality_status"] == "VERIFIED"]
    quarantine = [r for r in kept if r["quality_status"] == "QUARANTINE"]
    rejected = [r for r in kept if r["quality_status"] == "REJECTED"]
    commercial, blocked = filter_commercial(verified, REG)
    write_jsonl(OUT / "verified.jsonl", verified)
    write_jsonl(OUT / "linguistic.jsonl", [
        {"record_id": r["record_id"], "linguistic_text": r.get("linguistic_text"), "tokens": r.get("linguistic_tokens")}
        for r in verified
    ])
    write_jsonl(OUT / "commercial_admissible.jsonl", commercial)
    write_jsonl(OUT / "quarantine.jsonl", quarantine)
    write_jsonl(OUT / "rejected.jsonl", rejected + dups)
    doc_tokens = [r["documental_tokens"] for r in verified]
    ling_tokens = [r["linguistic_tokens"] for r in verified]
    summary = {
        "extracted": len(raw),
        "verified": len(verified),
        "quarantine": len(quarantine),
        "rejected": len(rejected),
        "duplicates": len(dups),
        "commercial_admissible": len(commercial),
        "blocked": len(blocked),
        "tokenizer": "whitespace_regex_S_plus",
        "documental_tokens_sum": sum(doc_tokens),
        "linguistic_tokens_sum": sum(ling_tokens),
        "documental_median": median(doc_tokens),
        "linguistic_median": median(ling_tokens),
        "headings_removed": sum(1 for r in verified if r.get("heading_removed")),
        "provenance_ok_verified": all(r.get("provenance_ok") for r in verified),
        "extraction_stamp_utc": stamp,
        "note_supervisor_baseline": "Conteggio precedente atteso 18911/18800 e mediane 122/121 sullo stesso tokenizer",
    }
    (RES / "pipeline_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    # sqlite index
    db = OUT / "biblioteca_d01.sqlite"
    if db.exists():
        db.unlink()
    con = sqlite3.connect(db)
    con.execute(
        "CREATE TABLE records (record_id TEXT PRIMARY KEY, source_id TEXT, quality_status TEXT, tokens_doc INT, tokens_ling INT, json TEXT)"
    )
    for r in verified:
        con.execute(
            "INSERT INTO records VALUES (?,?,?,?,?,?)",
            (r["record_id"], r["source_id"], r["quality_status"], r["documental_tokens"], r["linguistic_tokens"], json.dumps(r, ensure_ascii=False)),
        )
    con.commit()
    con.close()
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
