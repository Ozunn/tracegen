"""Unitizzazione pensiero per genere (CLiC-it aware; PySBD opzionale)."""
from __future__ import annotations

import re
from typing import Any

from studio.services.corpus_ocr import clean_ocr

_SENT_END = re.compile(r"[.!?…»\"]\s*$")
_CONT_START = re.compile(
    r"^(E|Ed|Ma|Per[oò]|Poi|Cos[iì]|Quindi|Dunque|Perch[eé]|Se)\b",
    re.I,
)
_SENT_SPLIT = re.compile(r"(?<=[.!?…])\s+")
_VERSE_LEAD = re.compile(r"^(?:[i\*»>]|\d+)[\s.\-]+(.+)$")

# Profili genere -> comportamento
PROFILES = {
    "aforisma": {"merge": True, "split": False, "max_words": 40},
    "citazione": {"merge": True, "split": False, "max_words": 48},
    "capitolo_verso": {"merge": False, "split": False, "max_words": 24},
    "prosa_riflessiva": {"merge": True, "split": True, "max_words": 36},
}


def merge_incomplete_units(texts: list[str]) -> list[str]:
    out: list[str] = []
    i = 0
    while i < len(texts):
        cur = (texts[i] or "").strip()
        if not cur:
            i += 1
            continue
        while i + 1 < len(texts):
            nxt = (texts[i + 1] or "").strip()
            if not nxt:
                i += 1
                continue
            if (not _SENT_END.search(cur)) and _CONT_START.match(nxt):
                cur = f"{cur} {nxt}".strip()
                i += 1
                continue
            break
        out.append(cur)
        i += 1
    return out


def _split_sentence_splitter(text: str) -> list[str] | None:
    """sentence-splitter IT (IJCoL 2026 best offline su Manzoni F1~0.94)."""
    try:
        from sentence_splitter import SentenceSplitter  # type: ignore
    except Exception:  # noqa: BLE001
        return None
    splitter = SentenceSplitter(language="it")
    parts = [p.strip() for p in splitter.split(text) if p and p.strip()]
    return parts or None


def _split_pysbd(text: str) -> list[str] | None:
    """PySBD IT (MIT) se installato."""
    try:
        import pysbd  # type: ignore
    except Exception:  # noqa: BLE001
        return None
    seg = pysbd.Segmenter(language="it", clean=False)
    parts = [p.strip() for p in seg.segment(text) if p and p.strip()]
    return parts or None


def split_long_prose(text: str, *, max_words: int = 36) -> tuple[list[str], str]:
    """Solo prosa lunga: SentenceSplitter -> PySBD -> regex. Mai su aforismi."""
    t = (text or "").strip()
    if not t:
        return [], "empty"
    if len(t.split()) <= max_words:
        return [t], "noop"
    parts = _split_sentence_splitter(t)
    engine = "sentence_splitter"
    if parts is None:
        parts = _split_pysbd(t)
        engine = "pysbd"
    if parts is None:
        parts = _SENT_SPLIT.split(t)
        engine = "regex_punct"
    out: list[str] = []
    for p in parts:
        s = p.strip()
        if not s:
            continue
        if len(s.split()) < 3:
            continue
        out.append(s)
    return (out or [t]), engine


def unitize_text(text: str, genre: str = "aforisma") -> list[dict[str, Any]]:
    """Algoritmo unico a prova di bomba per un pezzo di testo."""
    prof = PROFILES.get(genre) or PROFILES["aforisma"]
    ocr = clean_ocr(text)
    t = ocr["text"]
    if genre == "capitolo_verso":
        m = _VERSE_LEAD.match(t)
        if m:
            t = clean_ocr(m.group(1))["text"]
    chunks = [t]
    engine = "noop"
    if prof["split"]:
        chunks, engine = split_long_prose(t, max_words=int(prof["max_words"]))
    out: list[dict[str, Any]] = []
    for c in chunks:
        again = clean_ocr(c)
        wc = len(again["text"].split())
        too_long = wc > int(prof["max_words"]) and genre == "prosa_riflessiva"
        out.append(
            {
                "text": again["text"],
                "genre": genre,
                "ocr_suspect": again["ocr_suspect"] or too_long,
                "too_long": too_long,
                "pipeline": "corpus_units_v2",
                "splitter": engine,
            }
        )
    return out


def units_from_texts(
    texts: list[str],
    *,
    genre: str = "aforisma",
    merge: bool | None = None,
    split_prose: bool | None = None,
) -> list[dict[str, Any]]:
    prof = PROFILES.get(genre) or PROFILES["aforisma"]
    do_merge = prof["merge"] if merge is None else merge
    cleaned: list[str] = []
    for raw in texts:
        cleaned.append(clean_ocr(raw)["text"])
    if do_merge:
        cleaned = merge_incomplete_units(cleaned)
    units: list[dict[str, Any]] = []
    for t in cleaned:
        # split_prose override legacy
        g = genre
        if split_prose is True:
            g = "prosa_riflessiva"
        elif split_prose is False and genre == "prosa_riflessiva":
            g = "aforisma"
        units.extend(unitize_text(t, g))
    return units
