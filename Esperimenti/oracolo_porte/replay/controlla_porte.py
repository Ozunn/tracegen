"""Controllo delle porte a partire solo da questa cartella."""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> int:
    rows = []
    for line in (HERE / "frammenti.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    texts = [row["text"] for row in rows]
    letters = sorted({row["letter"] for row in rows})
    banks = defaultdict(lambda: defaultdict(set))
    for row in rows:
        banks[row["letter"]][row["role"]].add(int(row["number"]))
    total = 0
    for roles in banks.values():
        size = 1
        for role in ("SQUARE", "TRIANGLE", "CIRCLE"):
            size *= len(roles.get(role) or [])
        total += size
    pages = None
    try:
        import fitz

        pages = fitz.open(HERE / "Oracolo_Porte_24_A5.pdf").page_count
    except Exception as exc:
        print("PDF", exc)
    print("frammenti", len(rows), "unici", len(set(texts)))
    print("lettere", "".join(letters))
    print("letture", total, "pagine", pages)
    if len(rows) != 34 or len(set(texts)) != 34 or total != 160 or pages != 100:
        return 1
    if letters != ["A", "B", "C"] or "I" in letters or "O" in letters:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
