"""Costruisce ITALIAN_LIBRARY.jsonl da snapshot acquisiti (no traduzioni agente)."""
from __future__ import annotations

import hashlib
import json
import re
import urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "Biblioteca" / "ITALIAN_LIBRARY" / "raw"
SNAP = ROOT / "Biblioteca" / "ITALIAN_LIBRARY" / "snapshots"
LIB = ROOT / "Biblioteca" / "ITALIAN_LIBRARY"
OUT = LIB / "ITALIAN_LIBRARY.jsonl"


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def fetch(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "TracegenD01F/1.0"})
    dest.write_bytes(urllib.request.urlopen(req, timeout=120).read())


def clean_ocr(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"-\n(?=[a-zàèéìòù])", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def load_zappa() -> list[dict]:
    path = SNAP / "sc_zappa_units.jsonl"
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def parse_tagore(txt: str) -> list[dict]:
    body = clean_ocr(txt)
    # taglia frontespizi: inizia dopo tipiche frasi poetiche o dopo "traduzione"
    start = None
    for pat in [
        r"Ci avviciniamo al grande",
        r"Uccelli erranti",
        r"O compagnia di piccoli",
        r"\n1\n",
    ]:
        m = re.search(pat, body, re.I)
        if m:
            start = m.start()
            break
    if start is None:
        start = len(body) // 5
    body = body[start:]
    # unisci linee spezzate da OCR (¬ o - a fine riga gia' gestito)
    body = body.replace("¬", "")
    parts = [p.strip() for p in re.split(r"\n\s*\n+", body) if p.strip()]
    units = []
    junk = re.compile(
        r"(COLLEZIONE|SCIENZA POESIA|CARABBA|LANCIANO|INDICE|COPYRIGHT|ISBN|FRONTESPIZIO|"
        r"TRADUZIONE DI ED|UCCELLI MIGRANTI DI RABINDRANATH|ORNAMENTO DELLA CASA)",
        re.I,
    )
    for p in parts:
        p = re.sub(r"\s+", " ", p).strip(" .")
        if junk.search(p):
            continue
        if re.fullmatch(r"\d+", p) or len(p) < 20:
            continue
        wc = len(p.split())
        if wc < 5 or wc > 90:
            continue
        # richiede almeno una lettera minuscola italiana tipica / verbo
        if not re.search(r"[a-zàèéìòù]", p):
            continue
        units.append(
            {
                "record_id": f"D01F-TAG-{len(units)+1:04d}",
                "text_it": p,
                "language": "it",
                "provenance": "INTERNET_ARCHIVE_OCR",
                "author": "Rabindranath Tagore",
                "translator": "Eduardo Taglialatela",
                "work_title": "Uccelli migranti",
                "edition": "Carabba, Lanciano, 1918",
                "source_id": "ia_tagore_uccelli_migranti_1918",
                "source_locator": str(len(units) + 1),
                "license_id": "PD-IT-UE-translator-1937",
                "rights_status": "ADMISSIBLE",
                "editorial_status": "PENDING_EDITORIAL_REVIEW",
                "content_type": "aforisma",
                "schema_version": "tracegen_it_import_v1",
                "notes": "OCR DjVu; qualità da verificare; traduttore deceduto 1937",
                "text_hash": sha(p),
            }
        )
    return units


def parse_castellani(txt: str) -> list[dict]:
    body = clean_ocr(txt)
    # chapters often marked as Roman numerals or CAPITOLO
    # find translation body after INTRODUZIONE / after first Tao chapter cues
    # Prefer blocks starting with roman numerals on own line
    chunks = re.split(r"\n\s*([IVXLCDM]{1,8})\s*\n", body)
    units = []
    # chunks: text0, num1, text1, num2, text2...
    if len(chunks) < 3:
        # fallback: paragraph samples from later half
        half = body[len(body) // 3 :]
        paras = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n", half) if p.strip()]
        for p in paras:
            if 20 <= len(p.split()) <= 160 and not re.match(r"^(Copyright|ISBN|Sansoni)", p, re.I):
                units.append(_cast_unit(len(units) + 1, p, f"para:{len(units)+1}"))
            if len(units) >= 81:
                break
        return units

    for i in range(1, len(chunks) - 1, 2):
        num = chunks[i]
        text = re.sub(r"\s+", " ", chunks[i + 1]).strip()
        # skip long intro-like
        if len(text.split()) < 15:
            continue
        # take first ~200 words if chapter huge
        words = text.split()
        if len(words) > 220:
            text = " ".join(words[:220])
            scope = "EXCERPT"
        else:
            scope = "FULL"
        # filter front matter roman that aren't chapters (too bibliographic)
        if re.search(r"Copyright|ISBN|Sansoni Editore", text[:80]):
            continue
        units.append(_cast_unit(len(units) + 1, text, num, scope))
        if len(units) >= 90:
            break
    return units


def _cast_unit(n: int, text: str, loc: str, scope: str = "FULL") -> dict:
    return {
        "record_id": f"D01F-TAO-{n:04d}",
        "text_it": text,
        "language": "it",
        "provenance": "INTERNET_ARCHIVE_OCR",
        "author": "Laozi",
        "translator": "Alberto Castellani",
        "work_title": "La regola celeste",
        "edition": "Sansoni 1927 (OCR da ristampa anastatica IA)",
        "source_id": "ia_castellani_regola_celeste",
        "source_locator": loc,
        "translation_scope": scope,
        "license_id": "PD-IT-UE-translator-1932",
        "rights_status": "ADMISSIBLE",
        "editorial_status": "PENDING_EDITORIAL_REVIEW",
        "content_type": "tao_chapter",
        "schema_version": "tracegen_it_import_v1",
        "notes": "Traduzione Castellani PD; packaging edizioni moderne possono avere vincoli; OCR da verificare",
        "text_hash": sha(text),
    }


def parse_heusos(html: str) -> list[dict]:
    text = unescape(html)
    m = re.search(r"Il poema(.*?)Da portare via", text, flags=re.S | re.I)
    if not m:
        return []
    sec = re.sub(r"<[^>]+>", "\n", m.group(1))
    sec = re.sub(r"\*\*", "", sec)
    blocks = re.findall(
        r"(?:^|\n)\s*(\d{1,2})\s*\n(.*?)(?=(?:\n\s*\d{1,2}\s*\n)|\Z)",
        sec,
        flags=re.S,
    )
    units = []
    for num, body in blocks:
        body = re.sub(r"\s+", " ", body).strip()
        if len(body.split()) < 6:
            continue
        units.append(
            {
                "record_id": f"D01F-XXM-{int(num):04d}",
                "text_it": body,
                "language": "it",
                "provenance": "HEUSOS_HTML",
                "author": "attribuito a Sengcan",
                "translator": "Heusos (versione italiana dichiarata 'nostra')",
                "work_title": "Xin Xin Ming",
                "source_id": "heusos_xinxin_ming",
                "source_locator": str(int(num)),
                "license_id": "UNKNOWN_TRANSLATION",
                "rights_status": "RIGHTS_UNKNOWN",
                "editorial_status": "QUARANTINE",
                "content_type": "zen_stanza",
                "schema_version": "tracegen_it_import_v1",
                "notes": "Originale PD; traduzione IT di Heusos — non auto-ammettere commercialmente",
                "text_hash": sha(body),
            }
        )
    return units


def author_samples() -> list[dict]:
    texts = [
        "Talvolta ciò che difendiamo è proprio ciò che ci imprigiona.",
        "Anche il silenzio cambia quando impariamo ad ascoltarlo.",
        "La quiete non richiede che il mondo smetta di muoversi.",
        "Ciò che appare chiuso può ancora aprirsi se lo sguardo cambia.",
        "La traccia non è un ordine: è un invito a restare presenti.",
    ]
    out = []
    for i, t in enumerate(texts, 1):
        out.append(
            {
                "record_id": f"D01F-AUTH-{i:04d}",
                "text_it": t,
                "language": "it",
                "provenance": "AUTHOR_SUPPLIED",
                "source_id": "author_supplied_pilot",
                "rights_status": "ADMISSIBLE",
                "editorial_status": "PENDING_EDITORIAL_REVIEW",
                "content_type": "pensiero",
                "schema_version": "tracegen_it_import_v1",
                "text_hash": sha(t),
            }
        )
    return out


def main() -> int:
    # Tagore OCR correct filename
    tagore_path = RAW / "TagoreUccelliMigranti_djvu.txt"
    if not tagore_path.exists():
        fetch(
            "https://archive.org/download/tagoreuccellimigranti/TagoreUccelliMigranti_djvu.txt",
            tagore_path,
        )
    cast_path = RAW / "castellani_ia_djvu.txt"
    heusos_path = RAW / "heusos_xinxin_ming.html"

    rows: list[dict] = []
    rows.extend(load_zappa())
    if tagore_path.exists():
        rows.extend(parse_tagore(tagore_path.read_text(encoding="utf-8", errors="replace")))
    if cast_path.exists():
        rows.extend(parse_castellani(cast_path.read_text(encoding="utf-8", errors="replace")))
    if heusos_path.exists():
        rows.extend(parse_heusos(heusos_path.read_text(encoding="utf-8", errors="replace")))
    rows.extend(author_samples())

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    by = {}
    rights = {}
    for r in rows:
        sid = r.get("source_id") or r.get("collection_id") or "?"
        by[sid] = by.get(sid, 0) + 1
        rights[r.get("rights_status")] = rights.get(r.get("rights_status"), 0) + 1
    summary = {"n": len(rows), "by_source": by, "by_rights": rights}
    (LIB / "LIBRARY_BUILD_SUMMARY.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (ROOT / "results" / "LIBRARY_BUILD_SUMMARY.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
