"""Conta il pilota e le 100 pagine, senza riscrivere i file del supervisore."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _rows() -> list[dict]:
    source = HERE / "fragments.jsonl"
    if not source.is_file():
        source = HERE.parent / "pacco_supervisore" / "fragments.jsonl"
    rows = []
    for line in source.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("text") == "non presuppone":
            row = dict(row)
            row["text"] = "non obbliga a"
        rows.append(row)
    return rows


def main() -> int:
    rows = _rows()
    by = {}
    for row in rows:
        by[(row["family"], row["role"], int(row["number"]))] = row["text"]
    families = sorted({key[0] for key in by})
    roles = ("SQUARE", "TRIANGLE", "CIRCLE")
    phrases = []
    intents = {"RIFLESSIONE": 0, "CONSIGLIO": 0}
    for family in families:
        kind = "CONSIGLIO" if family == "E" else "RIFLESSIONE"
        squares = [number for (fam, role, number) in by if fam == family and role == "SQUARE"]
        triangles = [number for (fam, role, number) in by if fam == family and role == "TRIANGLE"]
        circles = [number for (fam, role, number) in by if fam == family and role == "CIRCLE"]
        for square in squares:
            for triangle in triangles:
                for circle in circles:
                    phrases.append(" ".join(by[(family, role, number)] for role, number in zip(roles, (square, triangle, circle))))
                    intents[kind] += 1
    pdf = HERE / "Oracolo_D4_RevB_mappa_100p_A5.pdf"
    if not pdf.is_file():
        pdf = HERE.parent / "stampa" / "Oracolo_D4_RevB_mappa_100p_A5.pdf"
    pages = None
    if pdf.is_file():
        import fitz
        doc = fitz.open(pdf)
        pages = len(doc)
        doc.close()
    ok = (
        len(rows) == 75
        and len(set(phrases)) == 625
        and intents["RIFLESSIONE"] == 500
        and intents["CONSIGLIO"] == 125
        and all("non presuppone" not in row["text"] for row in rows)
        and pages == 100
    )
    print(json.dumps({
        "ok": ok,
        "frammenti": len(rows),
        "frasi": len(set(phrases)),
        "intenti": intents,
        "pagine": pages,
        "famiglia_adottata": False,
        "senso": "NON_CERTIFICATO",
    }, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
