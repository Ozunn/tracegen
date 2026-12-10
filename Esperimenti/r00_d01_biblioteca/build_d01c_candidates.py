"""Acquisizione e costruzione corpus candidati D01-C (PENDING_EDITORIAL_REVIEW)."""
from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from adapters.bilara_extract import load_dhp_dir
from adapters.gutenberg_extract import (
    file_meta,
    split_enchiridion_long,
    split_prophet_chapters,
    split_stray_birds,
    split_tao_legge,
    strip_gutenberg,
)
from adapters.openzen_extract import extract_divs, load_manifest, license_from_manifest, snapshot_hash
from adapters.wikisource_epictetus import units_from_snapshot as epictetus_units
from catalog_excluded_d01c import excluded_catalog_rows
from core.normalize import word_count

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / ".cache" / "candidates"
BIB = ROOT / "Biblioteca"
OUT_JSONL = BIB / "Candidati" / "CORPUS_CANDIDATI.jsonl"
OUT_CAT = BIB / "Review" / "CATALOGO_FONTI.csv"
OUT_DEC = BIB / "Review" / "EDITORIAL_DECISIONS.csv"
OUT_STATS = BIB / "Review" / "STATISTICHE.json"
MANIFEST = BIB / "Manifest" / "snapshot_manifest_d01c.json"
NOW = datetime.now(timezone.utc).isoformat()

PROPOSALS = {
    "tagore_stray_birds_en": "APPROVE_PRIORITY — alta coerenza poetico-esistenziale",
    "gibran_prophet_en": "APPROVE_PRIORITY — relazioni/identita/dolore; verificare IT PD",
    "tao_legge_en": "APPROVE_CONCEPTUAL — metafore vuoto/mutamento; non dogmatico",
    "epictetus_enchiridion_en": "SUPPORT — confronto con IT Leopardi",
    "stoicism_epictetus_it": "APPROVE_PRIORITY_IT — unica grande raccolta IT acquisita",
    "zen_gateless_barrier": "REVIEW_CAREFUL — koan utili ma non tutti autonomi",
    "zen_faith_in_mind": "APPROVE_CONCEPTUAL — versi contemplativi",
    "zen_wumenguan_zh": "CONCEPTUAL_ZH — testimone cinese PD",
    "buddhism_dhp_en_sujato": "APPROVE_CONCEPTUAL — versi; IT Candiani NC",
}


def rec(**kw):
    text = re.sub(r"\s+", " ", kw.pop("text")).strip()
    base = {
        "original_text": text,
        "normalized_text": text,
        "word_count": word_count(text),
        "documentary_status": "AUTHENTIC_CANDIDATE",
        "editorial_status": "PENDING_EDITORIAL_REVIEW",
        "approval_status": "PENDING",
        "extraction_version": "d01c_v1",
        "created_at": NOW,
        "editorial_compatibility": "PROPOSED",
    }
    base.update(kw)
    return base


def build_gutenberg() -> list:
    rows = []
    specs = [
        ("tagore_stray_birds_6524.txt", "pg_tagore_stray_birds_6524", "tagore_stray_birds_en",
         "Rabindranath Tagore", "Stray Birds", None, "Poesia_filosofica", "Multilingue",
         "PD-US-Gutenberg", "Project Gutenberg #6524 (US PD claimed)", "ADMISSIBLE",
         "https://www.gutenberg.org/ebooks/6524", 1916, "aforisma", split_stray_birds),
        ("gibran_prophet_58585.txt", "pg_gibran_prophet_58585", "gibran_prophet_en",
         "Kahlil Gibran", "The Prophet", None, "Poesia_filosofica", "Multilingue",
         "PD-US-Gutenberg", "Project Gutenberg #58585 (US PD claimed)", "ADMISSIBLE",
         "https://www.gutenberg.org/ebooks/58585", 1923, "parabola", split_prophet_chapters),
        ("legge_tao_te_ching_216.txt", "pg_legge_taoteching_216", "tao_legge_en",
         "Laozi (attrib.)", "Tao Te Ching", "James Legge", "Taoismo", "Multilingue",
         "PD-US-Gutenberg", "Project Gutenberg #216 Legge (US PD claimed)", "ADMISSIBLE",
         "https://www.gutenberg.org/ebooks/216", 1891, "capitolo", split_tao_legge),
        ("epictetus_enchiridion_long_132.txt", "pg_epictetus_long_132", "epictetus_enchiridion_en",
         "Epictetus", "The Enchiridion", "George Long", "Stoicismo", "Multilingue",
         "PD-US-Gutenberg", "Project Gutenberg #132 (US PD claimed)", "ADMISSIBLE",
         "https://www.gutenberg.org/ebooks/132", 1890, "massima", split_enchiridion_long),
    ]
    for fname, sid, cid, author, work, tr, trad, bucket, lic, licn, rights, url, year, ctype, splitter in specs:
        path = CACHE / fname
        if not path.exists():
            continue
        meta = file_meta(path)
        body = strip_gutenberg(path.read_text(encoding="utf-8", errors="replace"))
        for i, (loc, text) in enumerate(splitter(body), 1):
            if sid == "pg_epictetus_long_132" and i > 80:
                break
            rows.append(
                rec(
                    record_id=f"D01C-{cid[:3].upper()}-{i:04d}",
                    source_id=sid,
                    collection_id=cid,
                    text=text,
                    language="en",
                    tradition=trad,
                    corpus_bucket=bucket,
                    author=author,
                    work_title=work,
                    translator=tr,
                    edition=f"Gutenberg plain {fname}",
                    license_id=lic,
                    license=licn,
                    rights_status=rights,
                    source_locator=str(loc),
                    source_url=url,
                    source_snapshot_hash=meta["sha256"],
                    content_type=ctype,
                    publication_year=year,
                    notes="US_PD_claim; EU/IT commercial use to confirm per jurisdiction",
                )
            )
    return rows


def build_openzen() -> list:
    rows = []
    packs = [
        (CACHE / "openzen_gateless" / "gateless-barrier.xml",
         CACHE / "openzen_gateless" / "manifest.json",
         "openzen_gateless_barrier_ws", "zen_gateless_barrier",
         "Mumonkan / Gateless Barrier (ZH Wikisource witness)", "Zen", "zh"),
        (CACHE / "openzen_faith" / "faith-in-mind-en.xml",
         CACHE / "openzen_faith" / "manifest.json",
         "openzen_faith_in_mind_en", "zen_faith_in_mind",
         "Xin Xin Ming / Faith in Mind", "Zen", "en"),
        (CACHE / "openzen_wumenguan-1632.xml",
         CACHE / "openzen_wumenguan_manifest.json",
         "openzen_wumenguan_1632_zh", "zen_wumenguan_zh",
         "Wumenguan 1632 (Chinese)", "Zen", "zh"),
    ]
    url = "https://github.com/Fabulu/OpenZenTexts"
    for tei, manp, sid, cid, work, trad, lang in packs:
        if not tei.exists():
            continue
        manifest = load_manifest(manp) if manp.exists() else {}
        rights, lic_note = license_from_manifest(manifest)
        sh = snapshot_hash(tei)
        for i, u in enumerate(extract_divs(tei), 1):
            rows.append(
                rec(
                    record_id=f"D01C-ZEN-{cid[-6:]}-{i:03d}",
                    source_id=sid,
                    collection_id=cid,
                    text=u["text"],
                    language=lang,
                    tradition=trad,
                    corpus_bucket="Multilingue",
                    author="tradizione Zen",
                    work_title=work,
                    translator=manifest.get("translator") or "see_manifest",
                    edition="OpenZen TEI-P5",
                    license_id=lic_note[:80],
                    license=lic_note,
                    rights_status=rights,
                    source_locator=u["locator"],
                    source_url=url,
                    source_snapshot_hash=sh,
                    content_type="koan" if "gateless" in cid or "wumen" in cid else "verso",
                    notes="TEI availability authoritative; koan need context",
                )
            )
    return rows


def build_bilara() -> list:
    rows = []
    for i, u in enumerate(load_dhp_dir(CACHE / "bilara_dhp_en_sujato"), 1):
        rows.append(
            rec(
                record_id=f"D01C-DHP-{i:04d}",
                source_id="bilara_dhp_en_sujato",
                collection_id="buddhism_dhp_en_sujato",
                text=u["text"],
                language="en",
                tradition="Buddhismo",
                corpus_bucket="Multilingue",
                author="Dhammapada (canon)",
                work_title="Dhammapada",
                translator="Bhikkhu Sujato",
                edition="SuttaCentral bilara-data published",
                license_id="CC0",
                license="Bilara LICENSE.md CC0 for SC-supported Bilara translations",
                rights_status="ADMISSIBLE",
                source_locator=u["locator"],
                source_url="https://github.com/suttacentral/bilara-data/tree/published",
                source_snapshot_hash=u["snapshot_hash"],
                content_type="verso",
                notes="English conceptual corpus; not Italian grammar evidence",
            )
        )
    return rows


def write_catalog(collections: list) -> None:
    OUT_CAT.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "source_id", "collection_id", "title", "tradition", "author", "translator",
        "language", "edition", "source_url", "license", "rights_status", "n_units",
        "editorial_proposal", "notes",
    ]
    with OUT_CAT.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for c in collections:
            w.writerow({k: c.get(k, "") for k in fields})
    with OUT_DEC.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "source_id", "collection_id", "title", "language", "rights_status",
                "documentary_status", "editorial_proposal", "author_decision",
                "supervisor_decision", "notes",
            ],
        )
        w.writeheader()
        for c in collections:
            w.writerow(
                {
                    "source_id": c["source_id"],
                    "collection_id": c["collection_id"],
                    "title": c["title"],
                    "language": c["language"],
                    "rights_status": c["rights_status"],
                    "documentary_status": "CANDIDATE",
                    "editorial_proposal": c["editorial_proposal"],
                    "author_decision": "PENDING",
                    "supervisor_decision": "PENDING",
                    "notes": c["notes"],
                }
            )


def main() -> None:
    records = []
    records.extend(build_gutenberg())
    records.extend(build_openzen())
    records.extend(build_bilara())
    epi = ROOT / ".cache" / "snapshots_d01c" / "epitteto_manuale.json"
    if epi.exists():
        records.extend(epictetus_units(epi))

    OUT_JSONL.parent.mkdir(parents=True, exist_ok=True)
    with OUT_JSONL.open("w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    by = {}
    for r in records:
        by.setdefault(r["collection_id"], []).append(r)
    collections = []
    for cid, items in sorted(by.items()):
        r0 = items[0]
        collections.append(
            {
                "source_id": r0["source_id"],
                "collection_id": cid,
                "title": r0["work_title"],
                "tradition": r0["tradition"],
                "author": r0["author"],
                "translator": r0.get("translator") or "",
                "language": r0["language"],
                "edition": r0["edition"],
                "source_url": r0["source_url"],
                "license": r0["license"],
                "rights_status": r0["rights_status"],
                "n_units": len(items),
                "editorial_proposal": PROPOSALS.get(cid, "PENDING_REVIEW"),
                "notes": r0.get("notes") or "",
            }
        )
    collections.extend(excluded_catalog_rows())
    write_catalog(collections)

    stats = {
        "generated_at": NOW,
        "n_records": len(records),
        "by_tradition": dict(Counter(r["tradition"] for r in records)),
        "by_language": dict(Counter(r["language"] for r in records)),
        "by_rights": dict(Counter(r["rights_status"] for r in records)),
        "by_bucket": dict(Counter(r["corpus_bucket"] for r in records)),
        "by_collection": {c["collection_id"]: c["n_units"] for c in collections if c["n_units"]},
        "pending_approval": len(records),
        "excluded_catalog_rows": len(excluded_catalog_rows()),
    }
    OUT_STATS.write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")

    snaps = []
    for p in sorted(CACHE.rglob("*")):
        if not p.is_file():
            continue
        if p.suffix.lower() not in {".txt", ".xml", ".json", ".md", ".htm"}:
            continue
        if p.name == "timeline.json" and p.stat().st_size > 200_000:
            continue
        snaps.append(
            {
                "path": str(p.relative_to(ROOT)).replace("\\", "/"),
                "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                "bytes": p.stat().st_size,
            }
        )
    if epi.exists():
        snaps.append(
            {
                "path": str(epi.relative_to(ROOT)).replace("\\", "/"),
                "sha256": hashlib.sha256(epi.read_bytes()).hexdigest(),
                "bytes": epi.stat().st_size,
            }
        )
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps({"n": len(snaps), "files": snaps}, indent=2), encoding="utf-8")
    print(json.dumps({"records": len(records), "collections": len(collections), **stats}, ensure_ascii=False))


if __name__ == "__main__":
    main()
