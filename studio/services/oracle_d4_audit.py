"""Rilegge il PDF stampato. Non giudica il senso delle frasi."""
from __future__ import annotations

import math
import re
from collections import Counter
from pathlib import Path
from typing import Any

import fitz

from studio.services.oracle_d4 import load, norm

MM = 72.0 / 25.4


def _lines(page: fitz.Page) -> list[list[str]]:
    clip = fitz.Rect(0, 16 * MM, page.rect.width, page.rect.height - 14 * MM)
    words = page.get_text("words", clip=clip)
    rows: list[list[tuple]] = []
    for word in sorted(words, key=lambda item: (item[3], item[0])):
        if rows and abs(word[3] - rows[-1][0][3]) < 3:
            rows[-1].append(word)
        else:
            rows.append([word])
    lines: list[list[str]] = []
    for row in rows:
        row.sort(key=lambda item: item[0])
        lines.append([item[4] for item in row])
    return lines


def _bounds(page: fitz.Page, page_no: int, words: list[tuple]) -> list[str]:
    left = 15 * MM if page_no % 2 else 12 * MM
    right = page.rect.width - ((12 if page_no % 2 else 15) * MM)
    bad: list[str] = []
    for word in words:
        if word[0] < left - 0.8 or word[2] > right + 0.8:
            bad.append(word[4])
        if word[1] < 16 * MM - 0.8 or word[3] > page.rect.height - 14 * MM + 0.8:
            bad.append(word[4])
    return bad


def audit(pdf_path: Path, manifest: list[dict[str, Any]]) -> dict[str, Any]:
    book = load()
    lookup = book["lookup"]
    doc = fitz.open(pdf_path)
    try:
        if len(doc) != 100:
            return {"ok": False, "reason": "pagine", "n": len(doc)}
        printed: dict[int, str] = {}
        observed: list[list[int]] = [[], [], []]
        mismatches: list[Any] = []
        bounds: list[Any] = []
        for item in manifest:
            page_no = int(item["page"])
            page = doc[page_no - 1]
            # QPdfWriter arrotonda l'A5 al punto intero (420 x 595). Resta A5.
            if abs(page.rect.width - 148 * MM) > 1.0 or abs(page.rect.height - 210 * MM) > 1.0:
                return {
                    "ok": False,
                    "reason": "formato",
                    "page": page_no,
                    "got": [page.rect.width, page.rect.height],
                }
            clip = fitz.Rect(0, 16 * MM, page.rect.width, page.rect.height - 14 * MM)
            raw = page.get_text("words", clip=clip)
            bounds.extend([page_no, token] for token in _bounds(page, page_no, raw)[:4])
            tokens = [token for line in _lines(page) for token in line]
            if item["kind"] == "choice":
                nums = [int(token) for token in tokens if re.fullmatch(r"\d{4}", token)]
                if nums != list(item["ids"]):
                    mismatches.append({"page": page_no, "kind": "choice"})
                observed[int(item["bank"]) - 1].extend(nums)
            else:
                entries: dict[int, list[str]] = {}
                current = None
                for token in tokens:
                    if re.fullmatch(r"\d{4}", token):
                        current = int(token)
                        entries[current] = []
                    elif current is not None:
                        entries[current].append(token)
                if list(entries) != list(item["ids"]):
                    mismatches.append({"page": page_no, "kind": "ordine"})
                for key, parts in entries.items():
                    text = " ".join(parts)
                    if text != lookup[key]["text"]:
                        mismatches.append({"page": page_no, "id": key, "got": text, "want": lookup[key]["text"]})
                    printed[key] = text
        pages = [item for item in manifest if item["kind"] == "dictionary"]
        dims = [len(group) for group in observed]
        total = math.prod(dims) if all(dims) else 0
        first = Counter(lookup[key]["type"] for key in observed[0]) if observed[0] else {}
        intents = {kind: count * (dims[1] if len(dims) > 2 else 0) * (dims[2] if len(dims) > 2 else 0) for kind, count in first.items()}
        ok = (
            not mismatches
            and not bounds
            and list(printed) == list(range(1, 4201))
            and observed == book["choices"]
            and len({norm(text) for text in printed.values()}) == 4200
            and intents.get("RIFLESSIONE", 0) * 5 == total * 4
        )
        return {
            "ok": ok,
            "pages": len(doc),
            "printed": len(printed),
            "mismatches": mismatches[:6],
            "bounds": bounds[:6],
            "formulations": total,
            "intents": intents,
            "words_min": min(item["words"] for item in pages),
            "words_max": max(item["words"] for item in pages),
            "distinct_min": min(item["distinct_tokens"] for item in pages),
            "distinct_max": max(item["distinct_tokens"] for item in pages),
            "font_pt": pages[0]["font_pt"],
            "philosophical_quality": "NON_GIUDICATA",
            "certified": False,
        }
    finally:
        doc.close()
