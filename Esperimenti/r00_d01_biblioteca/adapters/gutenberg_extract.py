"""Estrazione unita da testi plain Gutenberg (Tagore, Gibran, Tao Legge)."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple


LICENSE_MARKERS = (
    "project gutenberg",
    "gutenberg™",
    "gutenberg license",
    "end of the project gutenberg",
    "start of the project gutenberg",
    "this ebook is for the use of anyone",
    "*** start of",
    "*** end of",
)


def strip_gutenberg(text: str) -> str:
    """Taglia ai marcatori START/END con offset coerenti."""
    start = re.search(r"\*\*\*\s*START OF (THE )?PROJECT GUTENBERG EBOOK .+?\*\*\*", text, re.I)
    end = re.search(r"\*\*\*\s*END OF (THE )?PROJECT GUTENBERG EBOOK .+?\*\*\*", text, re.I)
    if start and end and end.start() > start.end():
        body = text[start.end() : end.start()]
    elif start:
        body = text[start.end() :]
    elif end:
        body = text[: end.start()]
    else:
        body = text
    # rimuovi trailer tipico se END assente/parziale
    cut = re.search(r"(?i)\n\s*updated editions will replace", body)
    if cut:
        body = body[: cut.start()]
    cut2 = re.search(r"(?i)\n\s*\*\*\*\s*START OF THE PROJECT GUTENBERG LICENSE", body)
    if cut2:
        body = body[: cut2.start()]
    return body.strip()


def verify_gutenberg_identity(path: Path, *, expected_title_substr: str, expected_author_substr: str) -> Tuple[bool, str, dict]:
    """Non usare solo l'ID numerico: verifica Title/Author nel preambolo."""
    raw = path.read_text(encoding="utf-8", errors="replace")
    head = raw[:2500]
    title_m = re.search(r"(?im)^Title:\s*(.+)$", head)
    author_m = re.search(r"(?im)^Author:\s*(.+)$", head)
    title = (title_m.group(1).strip() if title_m else "")
    author = (author_m.group(1).strip() if author_m else "")
    info = {"title": title, "author": author, "path": str(path)}
    if expected_title_substr.casefold() not in title.casefold():
        return False, "title_mismatch", info
    if expected_author_substr.casefold() not in author.casefold():
        return False, "author_mismatch", info
    return True, "identity_ok", info


def file_meta(path: Path) -> Dict[str, str]:
    raw = path.read_bytes()
    return {"sha256": hashlib.sha256(raw).hexdigest(), "bytes": str(len(raw)), "path": str(path)}


def _clean_unit_text(text: str) -> str:
    text = re.sub(r"\[Illustration:[^\]]*\]", " ", text, flags=re.I)
    text = re.sub(r"\s+", " ", text).strip()
    low = text.casefold()
    if any(m in low for m in LICENSE_MARKERS):
        # taglia al primo marker di licenza
        for m in LICENSE_MARKERS:
            idx = low.find(m)
            if idx > 40:
                text = text[:idx].strip()
                break
            if 0 <= idx <= 40:
                return ""
    return text.strip()


def split_stray_birds(body: str) -> List[tuple[str, str]]:
    """Stray Birds: linea numerica sola + testo. Non scartare il #1."""
    units = []
    parts = re.split(r"(?m)^(\d+)\s*\n", body)
    i = 1
    while i + 1 < len(parts):
        num, text = parts[i], parts[i + 1].strip()
        text = _clean_unit_text(text)
        # scarta solo il titolo dell'opera se e' l'unica riga
        if text.casefold() in {"stray birds", "by rabindranath tagore"}:
            i += 2
            continue
        if len(text) >= 10:
            units.append((num, text))
        i += 2
    return units


def split_prophet_chapters(body: str) -> List[tuple[str, str]]:
    """PG #58585: titoli assenti nel body; cue su testo normalizzato."""
    flat = _clean_unit_text(re.sub(r"\s+", " ", body))
    cues = [
        ("The Coming of the Ship", r"Almustafa, the chosen and the beloved"),
        ("On Love", r"Speak to us of _?Love_?"),
        ("On Marriage", r"And what of _?Marriage_?"),
        ("On Children", r"Speak to us of _?Children_?"),
        ("On Giving", r"Speak to us of _?Giving_?"),
        ("On Eating and Drinking", r"Speak to us of _?Eating and Drinking_?"),
        ("On Work", r"Speak to us of _?Work_?"),
        ("On Joy and Sorrow", r"Speak to us of _?Joy and Sorrow_?"),
        ("On Houses", r"Speak to us of _?Houses_?"),
        ("On Clothes", r"Speak to us of _?Clothes_?"),
        ("On Buying and Selling", r"Speak to us of _?Buying and Selling_?"),
        ("On Crime and Punishment", r"Speak to us of _?Crime and Punishment_?"),
        ("On Laws", r"But what of our _?Laws_?"),
        ("On Freedom", r"Speak to us of _?Freedom_?"),
        ("On Reason and Passion", r"Speak to us of _?Reason and Passion_?"),
        ("On Pain", r"Tell us of _?Pain_?"),
        ("On Self-Knowledge", r"Speak to us of _?Self[- ]Knowledge_?"),
        ("On Teaching", r"Speak to us of _?Teaching_?"),
        ("On Friendship", r"Speak to us of _?Friendship_?"),
        ("On Talking", r"Speak(?: to us)? of _?Talking_?"),
        ("On Time", r"what of _?Time_?\?"),
        ("On Good and Evil", r"Speak to us of _?Good and Evil_?"),
        ("On Prayer", r"Speak to us of _?Prayer_?"),
        ("On Pleasure", r"Speak to us of _?Pleasure_?"),
        ("On Beauty", r"Speak to us of _?Beauty_?"),
        ("On Religion", r"Speak to us of _?Religion_?"),
        ("On Death", r"We would ask now of _?Death_?"),
        ("The Farewell", r"And now it was evening"),
    ]
    hits = []
    for title, cue in cues:
        m = re.search(cue, flat, re.I)
        if m:
            hits.append((m.start(), title))
    hits.sort()
    units = []
    for i, (start, title) in enumerate(hits):
        end = hits[i + 1][0] if i + 1 < len(hits) else len(flat)
        text = _clean_unit_text(flat[start:end])
        if len(text) > 40:
            units.append((title, text))
    return units


def split_tao_legge(body: str) -> List[tuple[str, str]]:
    """Legge PG #216: capitoli Ch.N / N.1. / N. testo / N. solo."""
    norm = re.sub(r"(?m)^\s*Ch\.\s*(\d+)\.\s*", r"\n\1. ", body)
    # marker di inizio capitolo: linea che inizia con N. (1-81) non come sottosezione sola
    pattern = re.compile(r"(?m)^(\d{1,2})\.\s*(?:\d+\.\s*)?(.*)$")
    lines = norm.splitlines()
    chapters: Dict[int, List[str]] = {}
    current: Optional[int] = None
    for line in lines:
        m = pattern.match(line.strip())
        if m:
            n = int(m.group(1))
            rest = m.group(2) or ""
            if 1 <= n <= 81:
                # nuova sezione di capitolo se n cambia o e' tipico inizio
                if current is None or n != current:
                    # evita falsi positivi di sottosezioni 2. 3. dentro capitolo
                    if current is None or n == current + 1 or (n > current and n <= 81 and not chapters.get(n)):
                        current = n
                        chapters.setdefault(current, [])
                        if rest.strip():
                            chapters[current].append(rest.strip())
                        continue
        if current is not None:
            if line.strip():
                chapters[current].append(line.strip())
    units = []
    for n in sorted(chapters):
        text = _clean_unit_text(" ".join(chapters[n]))
        if len(text) > 20:
            units.append((str(n), text))
    return units
