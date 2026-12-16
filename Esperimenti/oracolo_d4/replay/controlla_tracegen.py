"""Rilegge il PDF di Tracegen senza aprire il programma.

Nella cartella del replay i tre file stanno accanto a questo script.
Nella cartella di lavoro usa la stampa e il dizionario del supervisore.
Non giudica se le frasi sono belle.
"""
from __future__ import annotations

import json
import math
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

import fitz

HERE = Path(__file__).resolve().parent
MM = 72.0 / 25.4


def _root() -> tuple[Path, Path, Path]:
    if (HERE / "dictionary.json").is_file():
        return HERE / "dictionary.json", HERE / "page_manifest.json", HERE / "Oracolo_D4_Tracegen_100p_A5.pdf"
    base = HERE.parent
    return (
        base / "pacco_supervisore" / "dictionary.json",
        base / "stampa" / "page_manifest.json",
        base / "stampa" / "Oracolo_D4_Tracegen_100p_A5.pdf",
    )


def _norm(text: str) -> str:
    folded = unicodedata.normalize("NFC", text).casefold().replace("’", "'")
    return " ".join(folded.split())


def _tokens(page: fitz.Page) -> list[str]:
    clip = fitz.Rect(0, 16 * MM, page.rect.width, page.rect.height - 14 * MM)
    words = page.get_text("words", clip=clip)
    rows: list[list[tuple]] = []
    for word in sorted(words, key=lambda item: (item[3], item[0])):
        if rows and abs(word[3] - rows[-1][0][3]) < 3:
            rows[-1].append(word)
        else:
            rows.append([word])
    out: list[str] = []
    for row in rows:
        row.sort(key=lambda item: item[0])
        out.extend(item[4] for item in row)
    return out


def main() -> int:
    dict_path, manifest_path, pdf_path = _root()
    book = json.loads(dict_path.read_text(encoding="utf-8"))
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    lookup = {int(row["id"]): row for row in book["rows"]}
    doc = fitz.open(pdf_path)
    printed: dict[int, str] = {}
    observed: list[list[int]] = [[], [], []]
    bad = 0
    for item in manifest:
        page = doc[int(item["page"]) - 1]
        if abs(page.rect.width - 148 * MM) > 1 or abs(page.rect.height - 210 * MM) > 1:
            print("formato", item["page"], page.rect)
            return 2
        tokens = _tokens(page)
        if item["kind"] == "choice":
            nums = [int(token) for token in tokens if re.fullmatch(r"\d{4}", token)]
            if nums != list(item["ids"]):
                bad += 1
            observed[int(item["bank"]) - 1].extend(nums)
        else:
            current = None
            entries: dict[int, list[str]] = {}
            for token in tokens:
                if re.fullmatch(r"\d{4}", token):
                    current = int(token)
                    entries[current] = []
                elif current is not None:
                    entries[current].append(token)
            for key, parts in entries.items():
                text = " ".join(parts)
                printed[key] = text
                if text != lookup[key]["text"]:
                    bad += 1
                    if bad < 4:
                        print("diversa", key, text)
    dims = [len(group) for group in observed]
    total = math.prod(dims)
    first = Counter(lookup[key]["type"] for key in observed[0])
    reflections = first["RIFLESSIONE"] * dims[1] * dims[2]
    sample = lookup[415]["text"] + " " + lookup[1501]["text"] + " " + lookup[3538]["text"]
    ok = (
        len(doc) == 100
        and bad == 0
        and list(printed) == list(range(1, 4201))
        and observed == book["choices"]
        and reflections * 5 == total * 4
        and "\u2019" in lookup[1501]["text"]
        and sample == printed[415] + " " + printed[1501] + " " + printed[3538]
    )
    print(json.dumps({
        "ok": ok,
        "pages": len(doc),
        "voci": len(printed),
        "formulazioni": total,
        "riflessioni": reflections,
        "consigli": total - reflections,
        "errori": bad,
        "senso": "NON_GIUDICATO",
    }, ensure_ascii=False))
    doc.close()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
