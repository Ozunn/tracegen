"""Corpus pilota da OCR pubblico dominio Giusti (Internet Archive) + spotcheck."""
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / ".cache"
CORPUS = ROOT / "corpus"

OCR_FILES = [
    CACHE / "raccoltadiprove00giusgoog_djvu.txt",
    CACHE / "bub_gb_PAOZTLWs1v4C_djvu.txt",
]


def normalize(s: str) -> str:
    s = s.replace("\u00ad", "")
    s = re.sub(r"\s+", " ", s).strip()
    # OCR fixes lievi
    s = s.replace(" ,", ",").replace(" .", ".")
    return s


def looks_like_proverb(line: str) -> bool:
    if not (3 <= len(line.split()) <= 20):
        return False
    if len(line) < 12 or len(line) > 140:
        return False
    low = line.casefold()
    bad = (
        "google",
        "digitized",
        "archive",
        "http",
        "pag.",
        "cap.",
        "illustraz",
        "proverbj",
        "proverbi toscani",
        "firenze",
        "monnier",
        "giusti",
    )
    if any(b in low for b in bad):
        return False
    # scarta righe troppo numeriche / indici
    if sum(ch.isdigit() for ch in line) > 3:
        return False
    # deve contenere lettere italiane
    if not re.search(r"[A-Za-zÀ-ÖØ-öø-ÿ]{3,}", line):
        return False
    # tipiche aperture proverbi
    return True


def extract_from_ocr(text: str) -> list[str]:
    out = []
    for raw in text.splitlines():
        line = normalize(raw)
        if not looks_like_proverb(line):
            continue
        # togli numerazione iniziale
        line = re.sub(r"^\d+[\).\-\s]+", "", line)
        line = line.strip(" -•*")
        if looks_like_proverb(line):
            out.append(line.rstrip("."))
    return out


def theme_guess(text: str) -> str:
    t = text.casefold()
    rules = [
        ("tempo", ("tempo", "giorno", "anno", "ora", "tardi")),
        ("lavoro", ("lavor", "fatica", "mestier")),
        ("amicizia", ("amic",)),
        ("denaro", ("denar", "sold", "quattr", "pover", "ricc")),
        ("parola", ("parol", "lingua", "dir ", "detto")),
        ("fortuna", ("fortun", "sorte")),
        ("amore", ("amor", "cuore")),
        ("verita", ("verit", "bugia", "mentir")),
        ("pazienza", ("pazien", "aspett")),
        ("casa", ("casa", "tetto")),
    ]
    for theme, keys in rules:
        if any(k in t for k in keys):
            return theme
    return "generale"


def syntax_guess(text: str) -> str:
    t = f" {text.casefold()} "
    if " se " in t or t.strip().startswith("se "):
        return "condizionale"
    if " chi " in t or t.strip().startswith("chi "):
        return "relativa_generica"
    if " non " in t:
        return "negazione"
    if " meglio " in t or " peggio " in t:
        return "comparativa"
    if "," in text or " e " in t:
        return "coordinazione"
    return "principale"


def main() -> None:
    CORPUS.mkdir(exist_ok=True)
    collected: list[str] = []
    src_info = []
    for path in OCR_FILES:
        if not path.exists():
            src_info.append({"file": path.name, "status": "MISSING"})
            continue
        raw = path.read_text(encoding="utf-8", errors="ignore")
        items = extract_from_ocr(raw)
        src_info.append(
            {
                "file": path.name,
                "bytes": len(raw),
                "extracted": len(items),
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "rights": "Giusti 1853 public domain OCR via Internet Archive",
            }
        )
        collected.extend(items)

    seen = set()
    uniq = []
    for t in collected:
        k = t.casefold()
        # filtro qualita OCR: almeno 60% lettere
        letters = sum(ch.isalpha() for ch in t)
        if letters / max(len(t), 1) < 0.7:
            continue
        if k not in seen:
            seen.add(k)
            uniq.append(t)

    # Preferisci diversita tematica / lunghezza: prendi fino a 300
    records = []
    for i, text in enumerate(uniq[:300], start=1):
        records.append(
            {
                "id": f"P{i:04d}",
                "text": text,
                "author": "tradizione popolare; raccolta Giuseppe Giusti",
                "source": "Raccolta di proverbi toscani, Firenze, Le Monnier, 1853",
                "url": "https://archive.org/details/raccoltadiprove00giusgoog",
                "rights_status": "PUBLIC_DOMAIN_WORK",
                "license_note": (
                    "Testo 1853 in pubblico dominio. OCR Internet Archive usato per "
                    "ricerca interna R00; possibili errori di OCR. Non redistribuire "
                    "l'OCR grezzo nel Must review: solo manifest + campione verificato."
                ),
                "n_words": len(text.split()),
                "theme": theme_guess(text),
                "syntax_guess": syntax_guess(text),
                "rhetoric_guess": "massima" if "meglio" not in text.casefold() else "comparazione",
                "semantics_status": "UNKNOWN",
                "verification": "ocr_auto_filtered",
            }
        )

    # Campione spotcheck: primi 25 + alcuni per tema
    sample = records[:25]
    themes = Counter(r["theme"] for r in records)
    lengths = Counter(r["n_words"] for r in records)
    syntax = Counter(r["syntax_guess"] for r in records)

    (CORPUS / "pilot_records.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n",
        encoding="utf-8",
    )
    manifest = {
        "count": len(records),
        "sources": src_info,
        "theme_hist": dict(themes),
        "length_hist": dict(sorted(lengths.items())),
        "syntax_hist": dict(syntax),
        "redistributable_full_ocr": False,
        "sample_for_review": "sample_review.json",
        "sha256_jsonl": hashlib.sha256((CORPUS / "pilot_records.jsonl").read_bytes()).hexdigest(),
    }
    (CORPUS / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (CORPUS / "sample_review.json").write_text(
        json.dumps(sample, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({"count": len(records), "themes": dict(themes), "syntax": dict(syntax)}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
