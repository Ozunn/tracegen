"""Adapter Pensieri Leopardi: identita pagina obbligatoria, due livelli di testo."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import List, Optional

from bs4 import BeautifulSoup

from core.levels import split_documental_linguistic
from core.normalize import word_count
from core.provenance import load_json, verify_mediawiki_unit
from core.validate import decide_quality, screen_artifact

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".cache" / "snapshots"
SOURCE_ID = "ws_leopardi_pensieri_1932"
TITLE_PREFIX = "Pensieri (Leopardi)/"
EXTRACTION_VERSION = "d01b_leopardi_v2"
LICENSE_ID = "CC-BY-SA-4.0"


def roman_key(suf: str) -> int:
    vals = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
    s = suf.upper()
    if not re.fullmatch(r"[IVXLCDM]+", s):
        return 10_000
    total = prev = 0
    for ch in reversed(s):
        v = vals[ch]
        total, prev = (total - v, prev) if v < prev else (total + v, v)
    return total


def extract_paragraphs(html: str) -> str:
    soup = BeautifulSoup(html or "", "lxml")
    root = soup.select_one(".prp-pages-output") or soup.select_one(".mw-parser-output")
    if root is None:
        return ""
    for sel in [".quality-msg", ".ws-noexport", "table.quality-msg", "style", "script"]:
        for n in root.select(sel):
            n.decompose()
    paras = []
    for p in root.find_all("p"):
        t = p.get_text(" ", strip=True)
        if not t:
            continue
        low = t.casefold()
        if "riletto e controllato" in low:
            continue
        paras.append(t)
    return "\n\n".join(paras).strip()


def unit_from_snapshot(path: Path) -> Optional[dict]:
    stem = path.stem.replace("leopardi_", "")
    meta_path = Path(str(path) + ".meta.json")
    meta = load_json(meta_path) if meta_path.exists() else None
    ok, reason, info = verify_mediawiki_unit(
        path,
        expected_title_prefix=TITLE_PREFIX,
        expected_suffix=stem,
        expected_source_id=SOURCE_ID,
        meta=meta,
    )
    data = load_json(path) or {}
    html = (data.get("parse") or {}).get("text") or ""
    original = extract_paragraphs(html)
    levels = split_documental_linguistic(original, stem)
    art, _ = screen_artifact(levels["documental_text"])
    qstat, qreasons = decide_quality(
        artifact_status=art,
        provenance_ok=ok,
        text=levels["linguistic_text"] or levels["documental_text"],
    )
    if ok and not levels["linguistic_text"]:
        qstat, qreasons = "QUARANTINE", ["empty_linguistic_body"]
    return {
        "record_id": f"D01-LEO-{stem}",
        "source_id": SOURCE_ID,
        "source_url": "https://it.wikisource.org/wiki/" + info.get("title", TITLE_PREFIX + stem).replace(" ", "_"),
        "source_revision": str(info.get("revid") or ""),
        "source_pageid": info.get("pageid"),
        "source_locator": f"Pensieri/{stem}",
        "source_snapshot_hash": info.get("snapshot_hash"),
        "author": "Giacomo Leopardi" if ok else None,
        "work_title": "Pensieri" if ok else None,
        "edition": "Trascrizione Wikisource da Indice BEIC 1858513 (1932)",
        "publication_year": 1932,
        "original_text": levels["documental_text"],
        "normalized_text": levels["documental_text"],
        "linguistic_text": levels["linguistic_text"],
        "heading_removed": levels["heading_removed"],
        "documental_tokens": levels["documental_tokens"],
        "linguistic_tokens": levels["linguistic_tokens"],
        "tokenizer": levels["tokenizer"],
        "language": "it-historical",
        "content_type": "pensiero",
        "patrimonio": "C",
        "license_id": LICENSE_ID,
        "license_url": "https://creativecommons.org/licenses/by-sa/4.0/",
        "license_scope": "contributi di trascrizione Wikimedia; opera Leopardi PD",
        "attribution": "Giacomo Leopardi, Pensieri; trascrizione it.wikisource.org (CC BY-SA 4.0)",
        "extraction_method": "wikisource_parse_html_prp",
        "extraction_version": EXTRACTION_VERSION,
        "quality_status": qstat,
        "quality_reasons": qreasons + ([reason] if not ok else []),
        "provenance_ok": ok,
        "provenance_reason": reason,
        "word_count": word_count(levels["documental_text"]),
        "syntactic_structure": "NOT_TESTED",
        "semantic_representation": "NOT_TESTED",
        "rhetorical_structure": "NOT_TESTED",
        "concept_ids": [],
        "editorial_compatibility": "NOT_TESTED",
    }


def extract_all(cache_dir: Path | None = None) -> List[dict]:
    cache_dir = cache_dir or CACHE
    paths = [p for p in cache_dir.glob("leopardi_*.json") if p.name.count(".") == 1]
    paths.sort(key=lambda p: roman_key(p.stem.replace("leopardi_", "")))
    return [unit_from_snapshot(p) for p in paths]
