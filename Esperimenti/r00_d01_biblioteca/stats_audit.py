"""Statistiche solo su VERIFIED + report audit provenienza."""
from __future__ import annotations

import json
import statistics
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "corpus"
RES = ROOT / "results"


def load_jsonl(path: Path):
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def main() -> None:
    verified = load_jsonl(OUT / "verified.jsonl")
    rejected = load_jsonl(OUT / "rejected.jsonl")
    quar = load_jsonl(OUT / "quarantine.jsonl")
    dups = load_jsonl(OUT / "duplicates.jsonl")
    lengths = [r["word_count"] for r in verified]
    lengths_sorted = sorted(lengths)
    def pct(p):
        if not lengths_sorted:
            return None
        i = int(round((p / 100) * (len(lengths_sorted) - 1)))
        return lengths_sorted[i]

    # lexical freq (normalized)
    bag = Counter()
    for r in verified:
        for w in r["normalized_text"].casefold().replace(".", " ").replace(",", " ").split():
            if len(w) > 3:
                bag[w] += 1

    stats = {
        "verified_n": len(verified),
        "rejected_n": len(rejected),
        "quarantine_n": len(quar),
        "duplicates_n": len(dups),
        "sources": dict(Counter(r["source_id"] for r in verified)),
        "content_types": dict(Counter(r["content_type"] for r in verified)),
        "length": {
            "min": min(lengths) if lengths else None,
            "max": max(lengths) if lengths else None,
            "median": statistics.median(lengths) if lengths else None,
            "p10": pct(10),
            "p90": pct(90),
            "mean": round(statistics.mean(lengths), 2) if lengths else None,
        },
        "provenance_coverage_verified": (
            sum(1 for r in verified if r.get("source_snapshot_hash") and r.get("source_url"))
            / len(verified)
            if verified
            else 0
        ),
        "rights_admissible_verified": all(r.get("rights_status") == "ADMISSIBLE" for r in verified),
        "top_tokens": bag.most_common(20),
        "note": "Nessuna struttura sintattica/semantica dichiarata estratta; solo conteggi testuali",
    }
    RES.mkdir(exist_ok=True)
    (RES / "stats.json").write_text(
        json.dumps(stats, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    # audit navigabile
    lines = [
        "# Audit provenienza D01 — record VERIFIED",
        "",
        "Ogni record punta allo snapshot e all'URL Wikisource.",
        "",
        "| record_id | locator | revid | words | url | snapshot_sha256 |",
        "|---|---|---|---|---|---|",
    ]
    for r in verified:
        lines.append(
            f"| {r['record_id']} | {r['source_locator']} | {r['source_revision']} | "
            f"{r['word_count']} | {r['source_url']} | `{r['source_snapshot_hash'][:16]}…` |"
        )
    lines.append("")
    lines.append("## Esempi di testo (anteprima)")
    for r in verified[:5]:
        lines.append(f"### {r['record_id']}")
        lines.append(r["normalized_text"][:400].replace("\n", " ") + "…")
        lines.append("")
    lines.append("## Scarti / quarantena (motivi)")
    for r in (rejected + quar)[:15]:
        lines.append(
            f"- {r.get('record_id', '?')}: {r.get('quality_status')} "
            f"{r.get('quality_reasons')}"
        )
    (RES / "AUDIT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({k: stats[k] for k in (
        "verified_n", "rejected_n", "quarantine_n", "duplicates_n", "length",
        "provenance_coverage_verified", "rights_admissible_verified",
    )}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
