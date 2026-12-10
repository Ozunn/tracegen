"""Organizza indici Biblioteca/ per tradizione e report fonti escluse."""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from catalog_excluded_d01c import excluded_catalog_rows

ROOT = Path(__file__).resolve().parent
BIB = ROOT / "Biblioteca"
JSONL = BIB / "Candidati" / "CORPUS_CANDIDATI.jsonl"
MAP = {
    "Zen": "Zen",
    "Buddhismo": "Buddhismo",
    "Taoismo": "Taoismo",
    "Stoicismo": "Stoicismo",
    "Poesia_filosofica": "Poesia_filosofica",
}


def main() -> None:
    rows = excluded_catalog_rows()
    lines = ["# Fonti escluse / deferred D01-C", ""]
    for r in rows:
        lines.append(
            f"- **{r['source_id']}** [{r['rights_status']}]: "
            f"{r['editorial_proposal']} — {r['notes']}"
        )
    (BIB / "Review" / "FONTI_ESCLUSE.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (ROOT / "FONTI_ESCLUSE.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    by = defaultdict(list)
    with JSONL.open(encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            by[r["tradition"]].append(r)
    for trad, items in by.items():
        d = BIB / MAP.get(trad, "Altre_tradizioni")
        d.mkdir(parents=True, exist_ok=True)
        with (d / "units.jsonl").open("w", encoding="utf-8") as out:
            for r in items:
                out.write(json.dumps(r, ensure_ascii=False) + "\n")
        (d / "README.md").write_text(
            f"# {trad}\n\nUnita candidate: {len(items)}\n"
            "Stato: PENDING_EDITORIAL_REVIEW\n"
            "Vedi ../Candidati/CORPUS_CANDIDATI.jsonl\n",
            encoding="utf-8",
        )
        print(trad, len(items))


if __name__ == "__main__":
    main()
