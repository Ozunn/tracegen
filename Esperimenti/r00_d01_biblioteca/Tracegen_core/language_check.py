"""Controllo lingua deterministico (non LLM). Fail-closed su dubbi."""
from __future__ import annotations

import re
from typing import Iterable

IT_FUNC = {
    "il", "lo", "la", "i", "gli", "le", "un", "uno", "una", "di", "a", "da", "in", "con",
    "su", "per", "tra", "fra", "che", "non", "piu", "più", "come", "anche", "quando",
    "questo", "questa", "quello", "quella", "sono", "essere", "della", "delle", "dello",
    "degli", "nella", "nelle", "nel", "dell", "all", "sulla", "del", "al", "e", "o", "ma",
    "se", "si", "sì", "cio", "ciò", "ogni", "senza", "dove", "chi", "cosa", "perche",
    "perché", "ancora", "molto", "poco", "tutto", "tutti", "noi", "voi", "loro", "mio",
    "tuo", "suo", "nostro", "vostro", "dentro", "nasce", "pace", "tempo", "cura", "forma",
    "forza", "noi",
}
EN_FUNC = {
    "the", "and", "with", "that", "which", "your", "you", "are", "is", "of", "to", "for",
    "from", "this", "these", "those", "have", "has", "was", "were", "be", "not", "but",
    "or", "as", "by", "on", "at", "it", "its", "their", "his", "her", "into", "about",
    "than", "then", "when", "what", "who", "whom", "ebook", "gutenberg", "peace", "silence",
    "within", "heart",
}
FR_FUNC = {
    "la", "le", "les", "des", "une", "un", "et", "dans", "est", "je", "suis", "paix",
    "silence", "avec", "pour", "que", "qui", "nous", "vous", "ils", "elle", "là", "la",
}
ES_FUNC = {
    "el", "los", "las", "una", "unos", "es", "una", "forma", "de", "fuerza", "calma",
    "que", "por", "para", "con", "como", "más", "pero", "esta", "este",
}
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
CYR_RE = re.compile(r"[\u0400-\u04FF]")
HEB_RE = re.compile(r"[\u0590-\u05FF]")
GRE_RE = re.compile(r"[\u0370-\u03FF]")
LATIN_RE = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ]")
TOKEN_RE = re.compile(
    r"[A-Za-zÀ-ÖØ-öø-ÿ']+|[\u4e00-\u9fff]+|[\u0400-\u04FF]+|[\u0590-\u05FF]+|[\u0370-\u03FF]+"
)


def _tokens(text: str) -> list[str]:
    return [m.group(0).casefold() for m in TOKEN_RE.finditer(text)]


def _count_hits(tokens: Iterable[str], lexicon: set[str]) -> int:
    return sum(1 for t in tokens if t in lexicon)


def check_language(text: str, morph_known_ratio: float | None = None) -> dict:
    tokens = _tokens(text)
    n = len(tokens)
    cjk = bool(CJK_RE.search(text))
    cyr = bool(CYR_RE.search(text))
    heb = bool(HEB_RE.search(text))
    gre = bool(GRE_RE.search(text))
    has_latin = bool(LATIN_RE.search(text))
    it_hits = _count_hits(tokens, IT_FUNC)
    en_hits = _count_hits(tokens, EN_FUNC)
    fr_hits = _count_hits(tokens, FR_FUNC)
    es_hits = _count_hits(tokens, ES_FUNC)
    accented = any(ch in text for ch in "àèéìòùÀÈÉÌÒÙ")
    # accenti non italiani tipici
    foreign_accent = any(ch in text for ch in "áíóúñÑ¿¡äöüÄÖÜß")
    base = {
        "it_hits": it_hits,
        "en_hits": en_hits,
        "fr_hits": fr_hits,
        "es_hits": es_hits,
        "n_tokens": n,
        "morph_known_ratio": morph_known_ratio,
        "cjk": cjk,
        "cyrillic": cyr,
        "hebrew": heb,
        "greek": gre,
    }

    if n == 0:
        return {"status": "LANGUAGE_UNKNOWN", "reason": "empty", **base}

    # script misti: latino + altri alfabeti
    foreign_script = cjk or cyr or heb or gre
    if foreign_script and has_latin:
        return {"status": "MIXED_LANGUAGE", "reason": "mixed_scripts", **base}
    if cjk and not has_latin:
        return {"status": "NON_ITALIAN", "reason": "cjk_chars", **base}
    if cyr and not has_latin:
        return {"status": "NON_ITALIAN", "reason": "cyrillic", **base}
    if heb and not has_latin:
        return {"status": "NON_ITALIAN", "reason": "hebrew", **base}
    if gre and not has_latin:
        return {"status": "NON_ITALIAN", "reason": "greek", **base}

    en_ratio = en_hits / max(n, 1)
    it_ratio = it_hits / max(n, 1)
    fr_ratio = fr_hits / max(n, 1)
    es_ratio = es_hits / max(n, 1)

    # francese / spagnolo: non dichiarare IT solo per un accento o articoli condivisi
    # "la/un/les" sono ambigui IT/FR: richiedono marker francesi distintivi
    fr_unique = {"paix", "silence", "dans", "suis", "avec", "vous", "ils", "elle", "là", "je", "est"}
    fr_distinctive = sum(1 for t in tokens if t in fr_unique)
    if fr_distinctive >= 1 and fr_hits >= 2:
        return {"status": "NON_ITALIAN", "reason": "french_markers", **base}
    if fr_hits >= 3 and fr_ratio > it_ratio and fr_distinctive >= 1:
        return {"status": "NON_ITALIAN", "reason": "french_density", **base}
    if es_hits >= 2 and es_ratio > it_ratio and ("ñ" in text.casefold() or es_hits >= 3):
        return {"status": "NON_ITALIAN", "reason": "spanish_markers", **base}
    if es_hits >= 3 and it_hits <= 2 and es_ratio >= it_ratio:
        return {"status": "NON_ITALIAN", "reason": "spanish_density", **base}

    en_unique = {"within", "heart", "peace", "silence", "with", "that", "which", "your", "the"}
    if en_hits >= 3 and it_hits == 0 and not accented:
        return {"status": "NON_ITALIAN", "reason": "english_markers", **base}
    if en_ratio >= 0.35 and it_ratio < 0.15 and not accented:
        return {"status": "NON_ITALIAN", "reason": "english_density", **base}
    if (en_hits >= 2 and (it_hits >= 1 or accented)) or any(t in en_unique for t in tokens) and it_hits >= 1:
        return {"status": "MIXED_LANGUAGE", "reason": "mixed_markers", **base}

    # morfologia aiuta solo se non ci sono segnali stranieri forti
    foreign_strong = fr_hits >= 2 or es_hits >= 2 or en_hits >= 2 or cjk or cyr
    if (
        morph_known_ratio is not None
        and morph_known_ratio >= 0.55
        and en_ratio < 0.2
        and not foreign_strong
    ):
        return {"status": "ITALIAN_COMPATIBLE", "reason": "morph_coverage", **base}

    if it_hits >= 2 or (accented and it_hits >= 1 and not foreign_accent):
        return {"status": "ITALIAN_COMPATIBLE", "reason": "it_signals", **base}
    if it_ratio >= 0.25 and not foreign_strong:
        return {"status": "ITALIAN_COMPATIBLE", "reason": "it_density", **base}

    # accento solo NON basta
    if accented and it_hits == 0:
        return {"status": "LANGUAGE_UNKNOWN", "reason": "accent_only_ambiguous", **base}
    if n <= 4:
        return {"status": "LANGUAGE_UNKNOWN", "reason": "short_ambiguous", **base}
    return {"status": "LANGUAGE_UNKNOWN", "reason": "insufficient_signals", **base}
