"""Adapter Manuale di Epitteto (trad. Leopardi) da snapshot MediaWiki parse."""
from __future__ import annotations

import re
from pathlib import Path
from typing import List, Optional

from bs4 import BeautifulSoup

from core.normalize import word_count
from core.provenance import file_sha256, load_json
from core.validate import decide_quality, screen_artifact

SOURCE_ID = "ws_epitteto_manuale_leopardi"
EXTRACTION_VERSION = "d01c_epictetus_v1"


def extract_paragraphs(html: str) -> List[str]:
    soup = BeautifulSoup(html or "", "lxml")
    root = soup.select_one(".prp-pages-output") or soup.select_one(".mw-parser-output")
    if root is None:
        return []
    for sel in [".quality-msg", ".ws-noexport", "table", "style", "script", "sup.reference"]:
        for n in root.select(sel):
            n.decompose()
    paras = []
    for p in root.find_all("p"):
        t = p.get_text(" ", strip=True)
        if not t or len(t) < 40:
            continue
        low = t.casefold()
        if "riletto e controllato" in low:
            continue
        if t.startswith("<dc:") or "dc:title" in low:
            continue
        if "creative commons" in low or "cc by-sa" in low:
            continue
        paras.append(re.sub(r"\s+", " ", t))
    return paras


def units_from_snapshot(path: Path) -> List[dict]:
    meta_path = Path(str(path) + ".meta.json")
    meta = load_json(meta_path) if meta_path.exists() else None
    data = load_json(path) or {}
    parse = data.get("parse") or {}
    title = parse.get("title") or ""
    digest = file_sha256(path)
    prov_ok = bool(meta) and meta.get("sha256") == digest and "Epitteto" in title
    reason = "provenance_ok" if prov_ok else ("missing_integrity_meta" if not meta else "identity_or_hash")
    html = parse.get("text") or ""
    paras = extract_paragraphs(html)
    out = []
    for i, text in enumerate(paras, 1):
        art, _ = screen_artifact(text)
        qstat, qreasons = decide_quality(artifact_status=art, provenance_ok=prov_ok, text=text)
        # documentale OK non implica approvazione editoriale
        out.append(
            {
                "record_id": f"D01C-EPI-{i:03d}",
                "source_id": SOURCE_ID,
                "collection_id": "stoicism_epictetus_it",
                "source_url": "https://it.wikisource.org/wiki/Manuale_di_Epitteto/Manuale",
                "source_revision": str(parse.get("revid") or ""),
                "source_pageid": parse.get("pageid"),
                "source_locator": f"Manuale/{i}",
                "source_snapshot_hash": digest,
                "author": "Epitteto",
                "translator": "Giacomo Leopardi",
                "work_title": "Manuale di Epitteto",
                "edition": "Wikisource ProofreadPage (trad. Leopardi)",
                "publication_year": None,
                "original_text": text,
                "normalized_text": text,
                "language": "it-historical",
                "content_type": "massima",
                "tradition": "Stoicismo",
                "corpus_bucket": "Italiano",
                "license_id": "CC-BY-SA-4.0",
                "license": "Trascrizione Wikisource CC BY-SA; opera antica PD; trad. Leopardi PD",
                "rights_status": "ADMISSIBLE",
                "attribution": "Epitteto, Manuale, trad. G. Leopardi; it.wikisource.org",
                "extraction_method": "wikisource_parse_html_prp",
                "extraction_version": EXTRACTION_VERSION,
                "quality_status": qstat,
                "quality_reasons": qreasons + ([reason] if not prov_ok else []),
                "provenance_ok": prov_ok,
                "provenance_reason": reason,
                "word_count": word_count(text),
                "documentary_status": "AUTHENTIC" if prov_ok and qstat == "VERIFIED" else "QUARANTINE",
                "editorial_status": "PENDING_EDITORIAL_REVIEW",
                "approval_status": "PENDING",
                "editorial_compatibility": "PROPOSED",
            }
        )
    return out
