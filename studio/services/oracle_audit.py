"""Legge i PDF stampati e ricostruisce i pensieri. Non usa il testo del generatore."""
from __future__ import annotations

import csv
import re
from collections import Counter
from pathlib import Path
from typing import Any

import fitz


def load_corpus(csv_path: Path) -> dict[str, str]:
    rows = list(
        csv.DictReader(csv_path.read_bytes().decode("utf-8-sig").splitlines(), delimiter=";")
    )
    return {r["testo"]: r["tipo"] for r in rows}


def _rows(page: fitz.Page) -> list[list[tuple]]:
    words = sorted(page.get_text("words"), key=lambda w: (w[1], w[0]))
    rows: list[list[tuple]] = []
    for word in words:
        if rows and abs(word[1] - rows[-1][0][1]) < 6:
            rows[-1].append(word)
        else:
            rows.append([word])
    return rows


def read_d1_banks(pdf_path: Path) -> dict[str, str]:
    doc = fitz.open(pdf_path)
    bank: dict[str, str] = {}
    try:
        for page in doc:
            mid = page.rect.width / 2
            for row in _rows(page):
                texts = [w[4] for w in row]
                if "-" in texts:
                    continue
                for side in (0, 1):
                    part = [w for w in row if (w[0] < mid) == (side == 0)]
                    part.sort(key=lambda w: w[0])
                    if len(part) < 2:
                        continue
                    code = part[0][4]
                    if re.fullmatch(r"[01]\d{3}", code):
                        bank[code] = " ".join(w[4] for w in part[1:])
    finally:
        doc.close()
    return bank


def outside(pdf_path: Path) -> list[str]:
    doc = fitz.open(pdf_path)
    bad: list[str] = []
    try:
        for index, page in enumerate(doc):
            rect = page.rect
            for word in page.get_text("words"):
                if word[0] < -1 or word[1] < -1 or word[2] > rect.width + 1 or word[3] > rect.height + 1:
                    bad.append(f"p{index}:{word[4]}")
                    if len(bad) > 8:
                        return bad
    finally:
        doc.close()
    return bad


def audit_d1(pdf_path: Path, csv_path: Path) -> dict[str, Any]:
    corpus = load_corpus(csv_path)
    bank = read_d1_banks(pdf_path)
    keys = [f"{i:03d}" for i in range(1000)]
    missing_addr = [addr for key in keys for addr in ("0" + key, "1" + key) if addr not in bank]
    texts = []
    if not missing_addr:
        texts = [bank["0" + key] + " " + bank["1" + key] for key in keys]
    found = set(texts)
    wanted = set(corpus)
    kinds = Counter(corpus[t] for t in texts if t in corpus)
    return {
        "ok": not missing_addr and found == wanted and len(texts) == len(set(texts)) == 1000,
        "pdf": pdf_path.name,
        "addresses": len(bank),
        "missing_addresses": missing_addr[:8],
        "unique_texts": len(set(texts)),
        "missing": len(wanted - found),
        "intruders": len(found - wanted),
        "types": dict(kinds),
        "clipped": outside(pdf_path),
        "crossed_0742_1074_in_corpus": (bank.get("0742", "") + " " + bank.get("1074", "")) in corpus,
    }


def read_d3_cards(pdf_path: Path) -> dict[str, dict[str, Any]]:
    doc = fitz.open(pdf_path)
    cards: dict[str, dict[str, Any]] = {}
    try:
        for page in doc:
            lines = [ln.strip() for ln in page.get_text().splitlines() if ln.strip()]
            i = 0
            while i < len(lines):
                if (
                    re.fullmatch(r"\d{2}", lines[i])
                    and i + 1 < len(lines)
                    and lines[i + 1] == "Pensiero da completare"
                ):
                    code = lines[i]
                    i += 3
                    template = lines[i - 1]
                    columns: dict[str, list[str]] = {}
                    for label in ("A", "B"):
                        if i >= len(lines) or lines[i] != label:
                            break
                        i += 1
                        words: list[str] = []
                        while i < len(lines) and len(words) < 5:
                            same = re.fullmatch(r"([1-5])\s+(.+)", lines[i])
                            if same:
                                words.append(same.group(2))
                                i += 1
                                continue
                            if re.fullmatch(r"[1-5]", lines[i]) and i + 1 < len(lines):
                                words.append(lines[i + 1])
                                i += 2
                                continue
                            break
                        columns[label] = words
                    cards[code] = {"template": template, "A": columns.get("A", []), "B": columns.get("B", [])}
                else:
                    i += 1
    finally:
        doc.close()
    return cards


def compose(template: str, word_a: str, word_b: str) -> str:
    """La maiuscola iniziale sta sulla parola, quando lo spazio e' il primo pezzo."""
    if template.startswith("[A]") and word_a:
        word_a = word_a[0].upper() + word_a[1:]
    if template.startswith("[B]") and word_b:
        word_b = word_b[0].upper() + word_b[1:]
    return template.replace("[A]", word_a).replace("[B]", word_b)


def audit_d3(pdf_path: Path, csv_path: Path) -> dict[str, Any]:
    corpus = load_corpus(csv_path)
    cards = read_d3_cards(pdf_path)
    texts: list[str] = []
    broken = []
    for code, card in cards.items():
        if len(card["A"]) != 5 or len(card["B"]) != 5 or "[A]" not in card["template"]:
            broken.append(code)
            continue
        for i, word_a in enumerate(card["A"], start=1):
            for j, word_b in enumerate(card["B"], start=1):
                texts.append(compose(card["template"], word_a, word_b))
    found = set(texts)
    wanted = set(corpus)
    kinds = Counter(corpus[t] for t in texts if t in corpus)
    return {
        "ok": (
            len(cards) == 40
            and not broken
            and len(texts) == len(set(texts)) == 1000
            and found == wanted
        ),
        "pdf": pdf_path.name,
        "cards": len(cards),
        "broken": broken,
        "unique_texts": len(set(texts)),
        "missing": len(wanted - found),
        "intruders": len(found - wanted),
        "types": dict(kinds),
        "clipped": outside(pdf_path),
    }
