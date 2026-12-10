"""Segmentazione e tokenizzazione: copertura totale dell'input."""
from __future__ import annotations

import re
from typing import List

SENT_SPLIT = re.compile(r"(?<=[.!?…])\s+(?=\S)")
# parola latina / cifre / script CJK / cirillico / altro simbolo
TOKEN_RE = re.compile(
    r"[A-Za-zÀ-ÖØ-öø-ÿ]+(?:'[A-Za-zÀ-ÖØ-öø-ÿ]+)?|"
    r"[0-9]+|"
    r"[\u4e00-\u9fff]+|"
    r"[\u0400-\u04FF]+|"
    r"\S",
    re.UNICODE,
)


def segment_sentences(text: str) -> List[str]:
    text = text.strip()
    if not text:
        return []
    parts = SENT_SPLIT.split(text)
    return [p.strip() for p in parts if p.strip()]


def tokenize(text: str) -> List[dict]:
    """Ogni carattere e' in un token o in un gap esplicito UNRECOGNIZED."""
    out: List[dict] = []
    i = 0
    cursor = 0
    for m in TOKEN_RE.finditer(text):
        if m.start() > cursor:
            gap = text[cursor : m.start()]
            if gap.strip() == "" and gap:
                # whitespace: registra ma non come parola
                out.append(
                    {
                        "i": i,
                        "surface": gap,
                        "start": cursor,
                        "end": m.start(),
                        "kind": "WHITESPACE",
                        "is_punct": False,
                    }
                )
                i += 1
            elif gap:
                out.append(
                    {
                        "i": i,
                        "surface": gap,
                        "start": cursor,
                        "end": m.start(),
                        "kind": "UNRECOGNIZED",
                        "is_punct": False,
                    }
                )
                i += 1
        surface = m.group(0)
        if re.fullmatch(r"[\u4e00-\u9fff]+", surface):
            kind = "CJK"
            is_punct = False
        elif re.fullmatch(r"[\u0400-\u04FF]+", surface):
            kind = "CYRILLIC"
            is_punct = False
        elif re.fullmatch(r"[^\w\s]", surface, re.UNICODE):
            kind = "PUNCT"
            is_punct = True
        else:
            kind = "WORD"
            is_punct = False
        out.append(
            {
                "i": i,
                "surface": surface,
                "start": m.start(),
                "end": m.end(),
                "kind": kind,
                "is_punct": is_punct,
            }
        )
        i += 1
        cursor = m.end()
    if cursor < len(text):
        gap = text[cursor:]
        out.append(
            {
                "i": i,
                "surface": gap,
                "start": cursor,
                "end": len(text),
                "kind": "UNRECOGNIZED" if gap.strip() else "WHITESPACE",
                "is_punct": False,
            }
        )
    # coverage assert helper fields
    covered = "".join(t["surface"] for t in out)
    if covered != text:
        out.append(
            {
                "i": len(out),
                "surface": "",
                "start": -1,
                "end": -1,
                "kind": "COVERAGE_ERROR",
                "is_punct": False,
                "note": f"len_covered={len(covered)} len_text={len(text)}",
            }
        )
    return out
