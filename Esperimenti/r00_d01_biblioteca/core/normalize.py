"""Normalizzazione non distruttiva (NFC, spazi). Preserva accenti e grafie."""
from __future__ import annotations

import re
import unicodedata


def normalize_text(original: str) -> str:
    if original is None:
        return ""
    s = unicodedata.normalize("NFC", original)
    s = s.replace("\u00ad", "")  # soft hyphen
    s = s.replace("\r\n", "\n").replace("\r", "\n")
    # unisci trattini di fine riga tipografici: parola-\ncontinua -> parolacontinua
    s = re.sub(r"(\w)-\n(\w)", r"\1\2", s)
    s = re.sub(r"[ \t]+\n", "\n", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    s = re.sub(r"[ \t]{2,}", " ", s)
    return s.strip()


def word_count(text: str) -> int:
    return len([w for w in re.findall(r"\S+", text)])


def assert_no_accent_strip(original: str, normalized: str) -> bool:
    """True se nessun carattere accentato e stato deaccentato silenziosamente."""
    def fold(s: str) -> str:
        nk = unicodedata.normalize("NFD", s)
        return "".join(c for c in nk if unicodedata.category(c) != "Mn")

    # se original ha accenti, normalized deve conservarli (stesso fold ma stessa lunghezza accentata)
    o_acc = sum(1 for c in original if unicodedata.combining(c) or unicodedata.category(c) == "Mn")
    # conta lettere con diacritici nella forma NFC
    def n_marked(s: str) -> int:
        n = 0
        for ch in s:
            d = unicodedata.normalize("NFD", ch)
            if len(d) > 1:
                n += 1
        return n

    return n_marked(normalized) >= n_marked(original) and fold(original) == fold(normalized)
