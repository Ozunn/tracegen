# -*- coding: utf-8 -*-
"""Estrae i Ricordi di Guicciardini dall'HTML Wikisource gia salvato."""
from __future__ import annotations

import json
import re
import unicodedata
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIC = HERE / "licenze"
READ_ON = "2026-12-15"
NUM_RE = re.compile(r"^(?:\[\d+\]|\d+)\.\s+")


def norm_key(text: str) -> str:
    raw = unicodedata.normalize("NFC", text)
    raw = NUM_RE.sub("", raw, count=1)
    raw = raw.casefold()
    raw = re.sub(r"\s+", " ", raw).strip()
    return raw

class WorkHtml(HTMLParser):
    """Testo dentro prp-pages-output, senza numeri di pagina ne note."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[dict] = []
        self.blocks: list[str] = []

    def _attrs(self, attrs: list[tuple[str, str | None]]) -> tuple[str, str]:
        cls = style = ""
        for key, val in attrs:
            if key == "class" and val:
                cls = val
            elif key == "style" and val:
                style = val
        return cls, style

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        cls, style = self._attrs(attrs)
        parent_skip = any(frame["skip"] for frame in self.stack)
        capture = any("prp-pages-output" in frame["cls"] for frame in self.stack)
        skip = parent_skip or tag in {"script", "style", "sup", "link"}
        if "numeropagina" in cls or "reference" in cls.split():
            skip = True
        is_block = False
        if capture and not skip:
            if tag == "p":
                is_block = True
            elif tag == "div" and "text-align:right" in style.replace(" ", ""):
                is_block = True
        frame = {"tag": tag, "cls": cls, "skip": skip, "block": is_block, "buf": []}
        if tag == "div" and "prp-pages-output" in cls:
            frame["cls"] = cls
        self.stack.append(frame)
        if tag == "br" and not skip:
            self._append("\n")

    def handle_endtag(self, tag: str) -> None:
        if not self.stack:
            return
        idx = len(self.stack) - 1
        while idx >= 0 and self.stack[idx]["tag"] != tag:
            idx -= 1
        if idx < 0:
            return
        frame = self.stack[idx]
        if frame["block"]:
            text = "".join(frame["buf"])
            text = re.sub(r"[ \t]+\n", "\n", text)
            text = re.sub(r"\n{3,}", "\n\n", text).strip()
            if text:
                self.blocks.append(text)
        del self.stack[idx:]

    def handle_data(self, data: str) -> None:
        self._append(data)

    def _append(self, data: str) -> None:
        if not data or not self.stack:
            return
        if any(frame["skip"] for frame in self.stack):
            return
        if not any("prp-pages-output" in frame["cls"] for frame in self.stack):
            return
        for frame in reversed(self.stack):
            if frame["block"]:
                frame["buf"].append(data)
                return


def keep_block(text: str) -> bool:
    folded = " ".join(text.split())
    if len(folded) < 12:
        return False
    upper = folded.upper()
    if upper in {"SERIE PRIMA", "SERIE SECONDA"}:
        return False
    if folded.lower().startswith("aggiunta cominciata"):
        return False
    return True


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def guicciardini_rows() -> list[dict]:
    specs = [
        (
            "sample_Ricordi_(Guicciardini)__Serie_prima.html",
            "Serie prima",
            "https://it.wikisource.org/wiki/Ricordi_(Guicciardini)/Serie_prima",
            "3750513",
        ),
        (
            "sample_Ricordi_(Guicciardini)__Serie_seconda.html",
            "Serie seconda (redirect di Ricordi (1530))",
            "https://it.wikisource.org/wiki/Ricordi_(Guicciardini)/Serie_seconda",
            "3750514",
        ),
    ]
    edition = (
        "Francesco Guicciardini, Ricordi, 1528/1530; "
        "trascrizione da Scritti politici e ricordi, "
        "a cura di Roberto Palmarocchi, 1933, BEIC 1844634. "
        "Solo il testo dell'autore. Note e apparato del curatore esclusi."
    )
    rows = []
    for name, series, url, revid in specs:
        html = (LIC / name).read_text(encoding="utf-8")
        parser = WorkHtml()
        parser.feed(html)
        kept = [b for b in parser.blocks if keep_block(b)]
        for block in kept:
            rows.append(
                {
                    "text": block,
                    "author": "Francesco Guicciardini",
                    "source_title": "Ricordi",
                    "source_url": url,
                    "edition": edition,
                    "license": "PD-IT-UE-author-1540",
                    "rights": "ADMISSIBLE",
                    "provenance": (
                        f"it.wikisource {series}; revid {revid}; "
                        f"lettura {READ_ON}; SAL 100%; "
                        "CC BY-SA 3.0 sulla trascrizione wiki, opera in PD"
                    ),
                    "collection_id": "guicciardini_ricordi",
                }
            )
    return rows
