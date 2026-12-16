"""Pulizia OCR deterministica (zona 20) — regole ispirate a post-OCR storici."""
from __future__ import annotations

import re
import unicodedata
from typing import Any

# Soft hyphen / line-break hyphenation (pd3f / ocr-fix / Polifonia-like)
_SOFT_JOIN = re.compile(r"[\u00ad¬]\s*")
_HYPHEN_EOL = re.compile(r"-\s*\n\s*")
_MULTISPACE = re.compile(r"[ \t\u00a0\u202f]+")
# OCR: digit 1 used as letter l before apostrophe
_ONE_APOS = re.compile(r"\b1(['’])")
# Broken words seen in Tagore OCR
_BROKEN_WORDS = (
    (re.compile(r"\bri\s+spose\b", re.I), "rispose"),
    (re.compile(r"\bso\s+spiro\b", re.I), "sospiro"),
    (re.compile(r"\bstra\s+scico\b", re.I), "strascico"),
    (re.compile(r"\boa-\s*lice\b", re.I), "calice"),
    (re.compile(r"\bs[uù]\s+bito\b", re.I), "subito"),
    (re.compile(r"\bgl(['’])\s+istanti\b", re.I), r"gl\1istanti"),
    (re.compile(r"\besu\s+beranza\b", re.I), "esuberanza"),
    (re.compile(r"\bcuruzzion\b", re.I), "corruzione"),
    (re.compile(r"\bmu\s+sica\b", re.I), "musica"),
    (re.compile(r"\bri\s+cordanza\b", re.I), "ricordanza"),
    (re.compile(r"\bmo\s+vimento\b", re.I), "movimento"),
    (re.compile(r"\bgra\s+zia\b", re.I), "grazia"),
    (re.compile(r"\bcom\s+pimento\b", re.I), "compimento"),
    (re.compile(r"\bari\s+di\b", re.I), "aridi"),
)
_SPACE_APOS = re.compile(r"(['’])\s+(?=[A-Za-zÀ-ÖØ-öø-ÿ])")
_OCR_SUSPECT = re.compile(
    r"(?i)(\b1['’])|(\bri\s+spose\b)|(\bso\s+spiro\b)|(\bstra\s+scico\b)|"
    r"(\boa-\s*lice\b)|(\bs[uù]\s+bito\b)|(\besu\s+ber)|(\bcuruzz)|"
    r"(\bmu\s+sica\b)|(\bri\s+cordanza\b)|(\bmo\s+vimento\b)|"
    r"(\bgra\s+zia\b)|(\bcom\s+pimento\b)|(\bari\s+di\b)|"
    r"(\[[^\]]{1,16}\])"
)


def normalize_unicode(text: str) -> str:
    t = unicodedata.normalize("NFC", text or "")
    t = t.replace("\r\n", "\n").replace("\r", "\n")
    return t


def clean_ocr(text: str) -> dict[str, Any]:
    """Restituisce testo pulito + flag se restano sospetti OCR."""
    raw = normalize_unicode(text)
    t = _SOFT_JOIN.sub("", raw)
    t = _HYPHEN_EOL.sub("", t)
    t = t.replace("\n", " ")
    t = _ONE_APOS.sub(r"l\1", t)
    for pat, rep in _BROKEN_WORDS:
        t = pat.sub(rep, t)
    t = _SPACE_APOS.sub(r"\1", t)
    t = _MULTISPACE.sub(" ", t).strip()
    suspect = bool(_OCR_SUSPECT.search(t))
    # residual: letter-digit mix inside tokens
    if re.search(r"[A-Za-zÀ-ÖØ-öø-ÿ]\d|\d[A-Za-zÀ-ÖØ-öø-ÿ]", t):
        suspect = True
    return {
        "text": t,
        "ocr_suspect": suspect,
        "pipeline": "corpus_ocr_v1",
        "changed": t != _MULTISPACE.sub(" ", raw.replace("\n", " ")).strip(),
    }


def still_broken(text: str) -> bool:
    return bool(_OCR_SUSPECT.search(text or ""))
